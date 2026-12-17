from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from auctions.models import AuctionLot
from .models import Notification, WatchlistItem
from .services import configure_auto_bid, disable_auto_bid, place_bid, sync_auction_states


@login_required
@require_POST
def place_bid_view(request, lot_code):
    """Validate and atomically place a bid on an AuctionLot."""
    redirect_to = request.META.get("HTTP_REFERER") or None
    buy_now = request.POST.get("buy_now") == "1"

    amount = None
    if not buy_now:
        raw_amount = (request.POST.get("amount") or "").replace(" ", "").strip()
        try:
            amount = Decimal(raw_amount)
        except (InvalidOperation, ValueError):
            messages.error(request, "Veuillez saisir un montant d'offre valide.")
            return redirect(redirect_to) if redirect_to else redirect("lot_detail", lot_code=lot_code)

    bid, lot, error = place_bid(lot_code=lot_code, user=request.user, amount=amount, buy_now=buy_now)
    if error:
        messages.error(request, error)
        if redirect_to:
            return redirect(redirect_to)
        return redirect("lot_detail", lot_code=lot_code)

    if buy_now:
        messages.success(
            request,
            f"Félicitations ! Achat immédiat confirmé sur {lot.lot_code} pour {int(bid.amount):,} MAD.".replace(",", " "),
        )
    else:
        messages.success(
            request,
            f"Offre de {int(bid.amount):,} MAD enregistrée avec succès sur {lot.lot_code}.".replace(",", " "),
        )
    return redirect(redirect_to) if redirect_to else redirect("lot_detail", lot_code=lot.lot_code)


def lot_live_state_view(request, lot_code):
    """HTMX fallback endpoint returning fresh bid history & status for a lot."""
    sync_auction_states()
    lot = get_object_or_404(AuctionLot, lot_code=lot_code)
    bids = list(
        lot.bids.select_related(
            "bidder", "bidder__individual_profile", "bidder__company_profile"
        ).order_by("-amount", "-created_at")[:15]
    )
    return render(
        request,
        "bids/partials/bid_history_rows.html",
        {"lot": lot, "bids": bids},
    )


@login_required
@require_POST
def configure_auto_bid_view(request, lot_code):
    """Enable or update user's Auto-Bid maximum amount on an AuctionLot."""
    raw_max = (request.POST.get("max_amount") or "").replace(" ", "").strip()
    try:
        max_amount = Decimal(raw_max)
    except (InvalidOperation, ValueError):
        messages.error(request, "Veuillez saisir un plafond maximum valide.")
        return redirect("lot_detail", lot_code=lot_code)

    agent, lot, error = configure_auto_bid(lot_code=lot_code, user=request.user, max_amount=max_amount)
    if error:
        messages.error(request, error)
        return redirect("lot_detail", lot_code=lot_code)

    if agent.is_active:
        messages.success(
            request,
            f"Agent Auto-Bid activé sur {lot.lot_code} jusqu'à {int(agent.max_amount):,} MAD.".replace(",", " "),
        )
    else:
        messages.warning(
            request,
            f"Un autre participant a déjà atteint ou dépassé votre plafond de {int(agent.max_amount):,} MAD.".replace(",", " "),
        )
    return redirect("lot_detail", lot_code=lot.lot_code)


@login_required
@require_POST
def disable_auto_bid_view(request, lot_code):
    """Disable user's Auto-Bid agent on an AuctionLot."""
    disable_auto_bid(lot_code=lot_code, user=request.user)
    messages.info(request, "Agent d'enchère automatique désactivé.")
    return redirect("lot_detail", lot_code=lot_code)


@login_required
@require_POST
def toggle_watchlist_view(request, lot_code):
    """Toggle WatchlistItem via HTMX or regular POST."""
    lot = get_object_or_404(AuctionLot, lot_code=lot_code)
    existing = WatchlistItem.objects.filter(user=request.user, lot=lot).first()
    if existing:
        existing.delete()
        is_watchlisted = False
    else:
        WatchlistItem.objects.create(user=request.user, lot=lot)
        is_watchlisted = True

    if request.headers.get("HX-Request"):
        html = render_to_string(
            "bids/partials/watchlist_button.html",
            {"lot": lot, "is_watchlisted": is_watchlisted},
            request=request,
        )
        return HttpResponse(html)
    return redirect(request.META.get("HTTP_REFERER") or "lot_detail", lot_code=lot.lot_code)


@login_required
@require_POST
def notifications_mark_read_view(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect(request.META.get("HTTP_REFERER") or "account_dashboard")
