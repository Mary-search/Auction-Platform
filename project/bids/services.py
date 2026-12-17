from datetime import timedelta
from decimal import Decimal
import uuid

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.utils import timezone

from auctions.models import Asset, AuctionLot, AuctionSession
from payments.models import DepositHold, Order, PlatformSettings
from .models import AutoBidConfig, Bid, Notification


def _broadcast_lot_event(lot_code: str, payload: dict):
    """Push real-time updates to lot detail and catalog WebSocket groups."""
    try:
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        safe_code = "".join(c if c.isalnum() or c in "-_" else "_" for c in lot_code)
        async_to_sync(channel_layer.group_send)(
            f"lot_{safe_code}",
            {"type": "bid_update", "payload": payload},
        )
        async_to_sync(channel_layer.group_send)(
            "auction_catalog",
            {"type": "catalog_update", "payload": payload},
        )
    except Exception:
        pass


def _schedule_broadcast(lot, bid=None, event_name="bid_placed"):
    """Schedule a WebSocket broadcast after the DB transaction commits."""
    payload = {
        "event": event_name,
        "lot_code": lot.lot_code,
        "current_price": float(lot.current_price),
        "bid_count": lot.bid_count,
        "ends_at": lot.ends_at.isoformat(),
        "status": lot.status,
    }
    if bid is not None:
        payload.update(
            {
                "bidder_id": bid.bidder_id,
                "bidder_name": bid.bidder.get_display_name(),
                "is_auto": bid.is_auto,
                "created_at": timezone.localtime(bid.created_at).strftime("%H:%M:%S"),
            }
        )
    lot_code = lot.lot_code
    transaction.on_commit(lambda: _broadcast_lot_event(lot_code, payload))


def create_order_for_won_lot(lot: AuctionLot, winner, winning_amount: Decimal) -> Order:
    """Create or return the adjudication settlement Order for a winning bidder."""
    existing = Order.objects.filter(lot=lot).first()
    if existing:
        return existing

    cfg = PlatformSettings.get_solo()
    locked_deposits = DepositHold.objects.filter(
        user=winner, lot=lot, status=DepositHold.Status.LOCKED
    )
    deposit_credited = sum((d.amount for d in locked_deposits), Decimal("0"))
    fee, net_total = Order.calculate_totals(
        winning_amount, cfg.default_adjudication_fee_percent, deposit_credited
    )
    return Order.objects.create(
        order_number=f"ORD-{timezone.now().strftime('%Y%m%d')}-{lot.id:04d}",
        lot=lot,
        buyer=winner,
        winning_amount=winning_amount,
        adjudication_fee=fee,
        deposit_credited=deposit_credited,
        net_total=net_total,
        payment_status=Order.PaymentStatus.PENDING,
    )


def _record_single_bid(lot: AuctionLot, user, amount: Decimal, cfg: PlatformSettings, is_auto: bool = False, buy_now: bool = False) -> Bid:
    """Internal helper (must be called inside transaction.atomic with locked lot)."""
    now = timezone.now()
    prev_winner_id = lot.winner_id

    lot.bids.filter(is_winning=True).update(is_winning=False)
    deposit_required = lot.compute_deposit(amount)
    bid = Bid.objects.create(
        lot=lot,
        bidder=user,
        amount=amount,
        deposit_required=deposit_required,
        is_winning=True,
        is_auto=is_auto,
    )

    lot.current_price = amount
    lot.bid_count = (lot.bid_count or 0) + 1
    lot.winner = user

    # Anti-sniping: extend ends_at if bid arrives within configured threshold
    ext_seconds = int(cfg.anti_sniping_extension_seconds or 0)
    if not buy_now and ext_seconds > 0 and (lot.ends_at - now).total_seconds() <= ext_seconds:
        lot.ends_at = now + timedelta(seconds=ext_seconds)
        lot.status = AuctionLot.Status.ENDING_SOON

    if buy_now:
        lot.status = AuctionLot.Status.SOLD
        lot.ends_at = now

    lot.save(update_fields=["current_price", "bid_count", "winner", "ends_at", "status"])

    DepositHold.objects.update_or_create(
        user=user,
        lot=lot,
        status=DepositHold.Status.LOCKED,
        defaults={
            "amount": deposit_required,
            "method": DepositHold.Method.CMI,
            "reference": f"CMI-{lot.id}-{user.id}-{uuid.uuid4().hex[:6].upper()}",
        },
    )

    if prev_winner_id and prev_winner_id != user.id:
        Notification.objects.create(
            user_id=prev_winner_id,
            notif_type=Notification.NotifType.OUTBID,
            title="Enchère surpassée",
            message=f"Une offre supérieure ({int(amount):,} MAD) a été placée sur le lot {lot.lot_code}.".replace(",", " "),
            lot=lot,
        )

    _schedule_broadcast(lot, bid=bid, event_name="bid_placed")
    return bid


def _notify_exceeded_agents(lot: AuctionLot, current_needed: Decimal):
    """Deactivate and notify active auto-bid agents whose max_amount can no longer beat the auction."""
    exceeded = list(
        AutoBidConfig.objects.select_for_update()
        .filter(lot=lot, is_active=True, max_amount__lt=current_needed)
        .exclude(user_id=lot.winner_id)
    )
    for agent in exceeded:
        agent.is_active = False
        if not agent.exceeded_notified:
            agent.exceeded_notified = True
            Notification.objects.create(
                user=agent.user,
                notif_type=Notification.NotifType.OUTBID,
                title="Plafond Auto-Bid dépassé",
                message=(
                    f"Votre plafond automatique ({int(agent.max_amount):,} MAD) "
                    f"sur le lot {lot.lot_code} a été dépassé."
                ).replace(",", " "),
                lot=lot,
            )
        agent.save(update_fields=["is_active", "exceeded_notified", "updated_at"])


def _resolve_auto_bids(lot: AuctionLot, cfg: PlatformSettings):
    """
    Resolve all active AutoBidConfig agents on `lot` inside the caller's atomic lock.
    - Increases by minimum required increment (`lot.next_minimum_bid`).
    - Never exceeds any user's `max_amount`.
    - Supports multiple simultaneous Auto-Bid users cleanly (including large gaps & ties).
    """
    if not lot.is_open_for_bidding:
        return []

    placed_bids = []
    inc = lot.min_increment or Decimal("1000")
    step_count = 0
    max_step_by_step = 16

    while True:
        needed = lot.next_minimum_bid
        _notify_exceeded_agents(lot, needed)

        # Eligible challengers: active, not seller, not already winning, max_amount >= needed
        challengers = list(
            AutoBidConfig.objects.select_for_update()
            .filter(lot=lot, is_active=True, max_amount__gte=needed)
            .exclude(user_id=lot.winner_id)
            .exclude(user_id=lot.seller_id)
            .select_related("user")
            .order_by("-max_amount", "created_at", "id")
        )
        if not challengers:
            break

        winner_agent = None
        if lot.winner_id:
            winner_agent = (
                AutoBidConfig.objects.select_for_update()
                .filter(lot=lot, user_id=lot.winner_id, is_active=True)
                .select_related("user")
                .first()
            )

        # Tie check: if current winner already holds an equal-or-higher max placed earlier
        top_challenger = challengers[0]
        if (
            winner_agent
            and winner_agent.max_amount >= top_challenger.max_amount
            and (winner_agent.created_at, winner_agent.id) < (top_challenger.created_at, top_challenger.id)
        ):
            # Winner's earlier max matches top challenger's max; advance winner up to top_challenger.max_amount
            tie_amount = min(winner_agent.max_amount, top_challenger.max_amount)
            if tie_amount >= needed:
                b = _record_single_bid(lot, winner_agent.user, tie_amount, cfg, is_auto=True)
                placed_bids.append(b)
            # Challenger cannot win an earlier equal tie without exceeding their own max
            for ch in challengers:
                if ch.max_amount <= winner_agent.max_amount:
                    ch.is_active = False
                    if not ch.exceeded_notified:
                        ch.exceeded_notified = True
                        Notification.objects.create(
                            user=ch.user,
                            notif_type=Notification.NotifType.OUTBID,
                            title="Plafond Auto-Bid atteint",
                            message=(
                                f"Un enchérisseur prioritaire a atteint votre plafond de "
                                f"{int(ch.max_amount):,} MAD sur {lot.lot_code}."
                            ).replace(",", " "),
                            lot=lot,
                        )
                    ch.save(update_fields=["is_active", "exceeded_notified", "updated_at"])
            continue

        # Determine if two active agents are dueling across a large gap (> max_step_by_step)
        active_duelists = list(
            AutoBidConfig.objects.select_for_update()
            .filter(lot=lot, is_active=True, max_amount__gte=needed)
            .exclude(user_id=lot.seller_id)
            .select_related("user")
            .order_by("-max_amount", "created_at", "id")
        )

        if len(active_duelists) >= 2 and step_count >= max_step_by_step:
            top = active_duelists[0]
            runner_up = active_duelists[1]
            # Highest increment-aligned bid runner_up can reach without exceeding runner_up.max_amount
            steps_to_runner = int((runner_up.max_amount - needed) // inc)
            runner_peak = needed + (inc * max(0, steps_to_runner))
            if runner_peak > runner_up.max_amount:
                runner_peak = runner_up.max_amount

            if runner_up.user_id != lot.winner_id and runner_peak >= needed:
                b_runner = _record_single_bid(lot, runner_up.user, runner_peak, cfg, is_auto=True)
                placed_bids.append(b_runner)

            # Now top bids one increment above runner_peak (if within top.max_amount)
            next_needed = lot.next_minimum_bid
            if top.user_id != lot.winner_id and top.max_amount >= next_needed:
                b_top = _record_single_bid(lot, top.user, next_needed, cfg, is_auto=True)
                placed_bids.append(b_top)
            elif top.user_id != lot.winner_id and top.max_amount > lot.current_price and top.max_amount >= next_needed:
                b_top = _record_single_bid(lot, top.user, top.max_amount, cfg, is_auto=True)
                placed_bids.append(b_top)
            continue

        # Standard single-increment step: pick lowest-max challenger if winner is an auto-bidder
        # (or top challenger if winner is manual), advancing by exact `needed` (`+min_increment`).
        chosen = challengers[-1] if (winner_agent and len(challengers) > 1) else top_challenger
        if chosen.max_amount < needed:
            break

        b = _record_single_bid(lot, chosen.user, needed, cfg, is_auto=True)
        placed_bids.append(b)
        step_count += 1

    # Final cleanup for any agents below current next_minimum_bid
    _notify_exceeded_agents(lot, lot.next_minimum_bid)
    return placed_bids


def place_bid(lot_code: str, user, amount: Decimal | None = None, buy_now: bool = False):
    """
    Atomically validate and record a manual bid on an AuctionLot,
    then trigger any eligible Auto-Bid agents.
    Returns (bid, lot, error_message).
    """
    now = timezone.now()
    cfg = PlatformSettings.get_solo()

    with transaction.atomic():
        lot = AuctionLot.objects.select_for_update().filter(lot_code=lot_code).first()
        if not lot:
            return None, None, "Lot introuvable."

        if lot.seller_id and lot.seller_id == user.id:
            return None, lot, "Vous ne pouvez pas enchérir sur un lot que vous avez créé."

        if lot.status in (AuctionLot.Status.SOLD, AuctionLot.Status.PAID, AuctionLot.Status.UNSOLD, AuctionLot.Status.CANCELLED):
            return None, lot, "Cette enchère est clôturée."

        if now < lot.starts_at or lot.status == AuctionLot.Status.UPCOMING:
            return None, lot, "Cette enchère n'a pas encore débuté."

        if now >= lot.ends_at:
            transaction.on_commit(lambda l_id=lot.id: close_lot_by_id(l_id))
            return None, lot, "Cette enchère est terminée."

        if lot.status not in (AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON):
            return None, lot, "Cette enchère n'est pas ouverte aux offres."

        if buy_now:
            if not lot.buy_now_price:
                return None, lot, "L'achat immédiat n'est pas disponible sur ce lot."
            amount = lot.buy_now_price
        else:
            if amount is None:
                return None, lot, "Veuillez saisir un montant d'offre valide."
            min_required = lot.next_minimum_bid
            if amount < min_required:
                return (
                    None,
                    lot,
                    f"Votre offre doit être d'au moins {int(min_required):,} MAD.".replace(",", " "),
                )

        bid = _record_single_bid(lot, user, amount, cfg, is_auto=False, buy_now=buy_now)

        if buy_now:
            AutoBidConfig.objects.filter(lot=lot, is_active=True).update(is_active=False)
            DepositHold.objects.filter(lot=lot, status=DepositHold.Status.LOCKED).exclude(user=user).update(
                status=DepositHold.Status.RELEASED
            )
            create_order_for_won_lot(lot, user, amount)
            Notification.objects.create(
                user=user,
                notif_type=Notification.NotifType.LOT_WON,
                title="Lot remporté (Achat immédiat)",
                message=f"Félicitations ! Vous avez acquis le lot {lot.lot_code} pour {int(amount):,} MAD.".replace(",", " "),
                lot=lot,
            )
        else:
            _resolve_auto_bids(lot, cfg)

    return bid, lot, None


def configure_auto_bid(lot_code: str, user, max_amount: Decimal):
    """
    Create or update an AutoBidConfig for `user` on `lot_code` and immediately resolve proxy bids.
    Returns (config, lot, error_message).
    """
    now = timezone.now()
    cfg = PlatformSettings.get_solo()

    with transaction.atomic():
        lot = AuctionLot.objects.select_for_update().filter(lot_code=lot_code).first()
        if not lot:
            return None, None, "Lot introuvable."

        if lot.seller_id and lot.seller_id == user.id:
            return None, lot, "Vous ne pouvez pas configurer un Auto-Bid sur votre propre lot."

        if lot.status in (AuctionLot.Status.SOLD, AuctionLot.Status.PAID, AuctionLot.Status.UNSOLD, AuctionLot.Status.CANCELLED):
            return None, lot, "Cette enchère est clôturée."

        if now < lot.starts_at or lot.status == AuctionLot.Status.UPCOMING:
            return None, lot, "Cette enchère n'a pas encore débuté."

        if now >= lot.ends_at:
            transaction.on_commit(lambda l_id=lot.id: close_lot_by_id(l_id))
            return None, lot, "Cette enchère est terminée."

        if lot.winner_id == user.id:
            if max_amount < lot.current_price:
                return (
                    None,
                    lot,
                    f"Votre plafond doit être au moins égal à votre offre actuelle ({int(lot.current_price):,} MAD).".replace(",", " "),
                )
        else:
            min_required = lot.next_minimum_bid
            if max_amount < min_required:
                return (
                    None,
                    lot,
                    f"Votre plafond maximum doit être d'au moins {int(min_required):,} MAD.".replace(",", " "),
                )

        # Ensure updated_at refreshes cleanly if re-activating or changing max
        agent, created = AutoBidConfig.objects.update_or_create(
            lot=lot,
            user=user,
            defaults={
                "max_amount": max_amount,
                "is_active": True,
                "exceeded_notified": False,
            },
        )

        _resolve_auto_bids(lot, cfg)
        agent.refresh_from_db()

    return agent, lot, None


def disable_auto_bid(lot_code: str, user):
    """Disable a user's active AutoBidConfig on a lot."""
    lot = AuctionLot.objects.filter(lot_code=lot_code).first()
    if not lot:
        return False
    AutoBidConfig.objects.filter(lot=lot, user=user).update(is_active=False)
    return True


def close_lot_by_id(lot_id: int) -> str | None:
    """Atomically close a single expired lot and perform winner selection & deposit handling."""
    with transaction.atomic():
        lot = AuctionLot.objects.select_for_update().filter(pk=lot_id).first()
        if not lot or lot.status not in (AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON, AuctionLot.Status.UPCOMING):
            return None

        now = timezone.now()
        if now < lot.ends_at:
            return None

        # Deactivate all Auto-Bid agents when auction ends
        AutoBidConfig.objects.filter(lot=lot, is_active=True).update(is_active=False)

        highest_bid = lot.bids.select_related("bidder").order_by("-amount", "created_at").first()

        if not highest_bid:
            lot.status = AuctionLot.Status.UNSOLD
            lot.unsold_reason = "Absence de soumissionnaire"
            lot.winner = None
            lot.save(update_fields=["status", "unsold_reason", "winner"])
            DepositHold.objects.filter(lot=lot, status=DepositHold.Status.LOCKED).update(
                status=DepositHold.Status.RELEASED
            )
            lot.assets.update(disposition_status=Asset.DispositionStatus.ELIGIBLE_VENTE)
            new_state = "UNSOLD"

        elif lot.reserve_price and highest_bid.amount < lot.reserve_price:
            lot.status = AuctionLot.Status.UNSOLD
            lot.unsold_reason = "Offres inférieures au prix de réserve domanial"
            lot.winner = None
            lot.bids.filter(is_winning=True).update(is_winning=False)
            lot.save(update_fields=["status", "unsold_reason", "winner"])
            DepositHold.objects.filter(lot=lot, status=DepositHold.Status.LOCKED).update(
                status=DepositHold.Status.RELEASED
            )
            lot.assets.update(disposition_status=Asset.DispositionStatus.ELIGIBLE_VENTE)
            other_bidders = set(lot.bids.values_list("bidder_id", flat=True))
            for uid in other_bidders:
                Notification.objects.create(
                    user_id=uid,
                    notif_type=Notification.NotifType.LOT_LOST,
                    title="Enchère clôturée (Infructueux)",
                    message=f"Le lot {lot.lot_code} a été clôturé sans adjudication (prix de réserve non atteint). Votre caution est libérée.",
                    lot=lot,
                )
            new_state = "UNSOLD"

        else:
            winner = highest_bid.bidder
            lot.status = AuctionLot.Status.SOLD
            lot.winner = winner
            lot.current_price = highest_bid.amount
            lot.bids.exclude(pk=highest_bid.pk).filter(is_winning=True).update(is_winning=False)
            if not highest_bid.is_winning:
                highest_bid.is_winning = True
                highest_bid.save(update_fields=["is_winning"])
            lot.save(update_fields=["status", "winner", "current_price"])

            DepositHold.objects.filter(lot=lot, status=DepositHold.Status.LOCKED).exclude(user=winner).update(
                status=DepositHold.Status.RELEASED
            )
            create_order_for_won_lot(lot, winner, highest_bid.amount)

            lot.assets.update(
                disposition_status=Asset.DispositionStatus.ADJUGE_ATTENTE_ENLEVEMENT,
                adjudicataire_info=f"Adjudicataire: {winner.get_display_name()}",
            )

            Notification.objects.create(
                user=winner,
                notif_type=Notification.NotifType.LOT_WON,
                title="Lot remporté !",
                message=f"Félicitations ! Vous avez remporté le lot {lot.lot_code} pour {int(highest_bid.amount):,} MAD. Procédez au règlement.".replace(",", " "),
                lot=lot,
            )
            losing_uids = set(lot.bids.exclude(bidder=winner).values_list("bidder_id", flat=True))
            for uid in losing_uids:
                Notification.objects.create(
                    user_id=uid,
                    notif_type=Notification.NotifType.LOT_LOST,
                    title="Enchère clôturée",
                    message=f"Le lot {lot.lot_code} a été adjugé à un autre enchérisseur. Votre caution a été libérée.",
                    lot=lot,
                )
            new_state = "SOLD"

    _schedule_broadcast(lot, event_name="lot_closed")
    return new_state


def sync_auction_states() -> dict:
    """
    Transition UPCOMING -> LIVE -> ENDING_SOON and close expired lots + sessions.
    Safe to invoke from management commands and views.
    """
    now = timezone.now()
    ending_soon_cutoff = now + timedelta(hours=1)

    activated = AuctionLot.objects.filter(
        status=AuctionLot.Status.UPCOMING,
        starts_at__lte=now,
        ends_at__gt=now,
    ).update(status=AuctionLot.Status.LIVE)

    ending_soon = AuctionLot.objects.filter(
        status=AuctionLot.Status.LIVE,
        starts_at__lte=now,
        ends_at__gt=now,
        ends_at__lte=ending_soon_cutoff,
    ).update(status=AuctionLot.Status.ENDING_SOON)

    expired_ids = list(
        AuctionLot.objects.filter(
            status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON, AuctionLot.Status.UPCOMING],
            ends_at__lte=now,
        ).values_list("id", flat=True)
    )
    sold_count = 0
    unsold_count = 0
    for lot_id in expired_ids:
        res = close_lot_by_id(lot_id)
        if res == "SOLD":
            sold_count += 1
        elif res == "UNSOLD":
            unsold_count += 1

    AuctionSession.objects.filter(
        status=AuctionSession.Status.SCHEDULED,
        opens_at__lte=now,
        closes_at__gt=now,
    ).update(status=AuctionSession.Status.LIVE)

    for sess in AuctionSession.objects.filter(status=AuctionSession.Status.LIVE, closes_at__lte=now):
        has_sold = sess.lots.filter(status__in=[AuctionLot.Status.SOLD, AuctionLot.Status.PAID]).exists()
        sess.status = AuctionSession.Status.AWARDED if has_sold else AuctionSession.Status.UNSOLD
        sess.save(update_fields=["status"])

    return {
        "activated": activated,
        "ending_soon": ending_soon,
        "sold": sold_count,
        "unsold": unsold_count,
    }
