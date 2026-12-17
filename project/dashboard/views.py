from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from accounts.models import UserDocument
from auctions.models import AuctionLot
from bids.models import AutoBidConfig, Bid, Notification, WatchlistItem
from bids.services import sync_auction_states
from payments.models import DepositHold, Order


@login_required
def account_dashboard_view(request):
    """Main user dashboard matching compte.png."""
    sync_auction_states()
    user = request.user

    total_bids_count = Bid.objects.filter(bidder=user).count()
    bid_lot_ids = list(
        Bid.objects.filter(bidder=user).values_list("lot_id", flat=True).distinct()
    )

    active_lots = list(
        AuctionLot.objects.filter(
            id__in=bid_lot_ids,
            status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON],
        )
        .select_related("category", "depot", "winner")
        .prefetch_related("images")
        .order_by("ends_at")
    )

    active_cards = []
    for lot in active_lots[:5]:
        user_max_bid = (
            Bid.objects.filter(lot=lot, bidder=user)
            .order_by("-amount")
            .values_list("amount", flat=True)
            .first()
            or Decimal("0")
        )
        active_cards.append(
            {
                "lot": lot,
                "is_leading": lot.winner_id == user.id,
                "user_last_bid": user_max_bid,
            }
        )

    locked_deposits_sum = sum(
        (
            d.amount
            for d in DepositHold.objects.filter(user=user, status=DepositHold.Status.LOCKED)
        ),
        Decimal("0"),
    )

    recent_notifications = list(
        Notification.objects.filter(user=user).select_related("lot").order_by("-created_at")[:6]
    )

    return render(
        request,
        "dashboard/overview.html",
        {
            "dash_nav": "dashboard",
            "total_bids_count": total_bids_count,
            "active_bids_count": len(active_lots),
            "locked_deposits_sum": locked_deposits_sum,
            "active_cards": active_cards,
            "recent_notifications": recent_notifications,
        },
    )


@login_required
def account_bids_view(request):
    """Full list of lots the user has bid on ('Mes Offres')."""
    sync_auction_states()
    user = request.user
    filter_state = request.GET.get("state", "all")

    bid_lot_ids = list(
        Bid.objects.filter(bidder=user).values_list("lot_id", flat=True).distinct()
    )
    lots = list(
        AuctionLot.objects.filter(id__in=bid_lot_ids)
        .select_related("category", "depot", "winner")
        .prefetch_related("images")
        .order_by("-created_at")
    )

    auto_bids_map = {
        ab.lot_id: ab for ab in AutoBidConfig.objects.filter(user=user, lot_id__in=bid_lot_ids)
    }

    rows = []
    for lot in lots:
        user_best = (
            Bid.objects.filter(lot=lot, bidder=user)
            .order_by("-amount")
            .values_list("amount", flat=True)
            .first()
        )
        is_leading = lot.winner_id == user.id
        is_open = lot.is_open_for_bidding
        if filter_state == "live" and not is_open:
            continue
        if filter_state == "winning" and not (is_open and is_leading):
            continue
        if filter_state == "outbid" and not (is_open and not is_leading):
            continue
        if filter_state == "closed" and is_open:
            continue

        rows.append(
            {
                "lot": lot,
                "user_best": user_best,
                "is_leading": is_leading,
                "is_open": is_open,
                "auto_bid": auto_bids_map.get(lot.id),
            }
        )

    return render(
        request,
        "dashboard/my_bids.html",
        {
            "dash_nav": "bids",
            "rows": rows,
            "filter_state": filter_state,
        },
    )


@login_required
def account_won_lots_view(request):
    """Won lots ready for payment or already settled ('Mes lots remportés')."""
    sync_auction_states()
    won_lots = list(
        AuctionLot.objects.filter(
            winner=request.user,
            status__in=[AuctionLot.Status.SOLD, AuctionLot.Status.PAID],
        )
        .select_related("category", "depot", "order")
        .prefetch_related("images")
        .order_by("-ends_at")
    )
    return render(
        request,
        "dashboard/won_lots.html",
        {
            "dash_nav": "won",
            "won_lots": won_lots,
        },
    )


@login_required
def account_watchlist_view(request):
    """Saved watchlist lots ('Favoris')."""
    sync_auction_states()
    items = list(
        WatchlistItem.objects.filter(user=request.user)
        .select_related("lot", "lot__category", "lot__depot", "lot__winner")
        .prefetch_related("lot__images")
        .order_by("-created_at")
    )
    lot_rows = []
    for item in items:
        lot = item.lot
        user_bid_state = None
        if Bid.objects.filter(lot=lot, bidder=request.user).exists():
            user_bid_state = "winning" if lot.winner_id == request.user.id else "outbid"
        lot_rows.append(
            {
                "lot": lot,
                "user_bid_state": user_bid_state,
                "is_watchlisted": True,
            }
        )
    return render(
        request,
        "dashboard/watchlist.html",
        {
            "dash_nav": "watchlist",
            "lot_rows": lot_rows,
        },
    )


@login_required
def account_payments_view(request):
    """Deposits (Cautions) and adjudication settlement orders ('Mes paiements')."""
    deposits = list(
        DepositHold.objects.filter(user=request.user).select_related("lot").order_by("-created_at")
    )
    orders = list(
        Order.objects.filter(buyer=request.user).select_related("lot").order_by("-created_at")
    )
    return render(
        request,
        "dashboard/payments.html",
        {
            "dash_nav": "payments",
            "deposits": deposits,
            "orders": orders,
        },
    )


@login_required
def account_documents_view(request):
    """User KYC/KYB and adjudication documents ('Mes documents')."""
    if request.method == "POST":
        title = (request.POST.get("title") or "").strip()
        doc_type = request.POST.get("doc_type", UserDocument.DocType.OTHER)
        file_obj = request.FILES.get("file")
        if title and file_obj:
            UserDocument.objects.create(
                user=request.user,
                title=title,
                doc_type=doc_type,
                file=file_obj,
            )
            messages.success(request, f"Document « {title} » téléversé avec succès.")
        else:
            messages.error(request, "Veuillez indiquer un titre et sélectionner un fichier.")
        return redirect("account_documents")

    documents = list(UserDocument.objects.filter(user=request.user).order_by("-uploaded_at"))
    return render(
        request,
        "dashboard/documents.html",
        {
            "dash_nav": "documents",
            "documents": documents,
            "doc_types": UserDocument.DocType.choices,
        },
    )


@login_required
def account_help_view(request):
    """Bidder assistance & support inside dashboard shell ('Aide')."""
    return render(request, "dashboard/help.html", {"dash_nav": "help"})
