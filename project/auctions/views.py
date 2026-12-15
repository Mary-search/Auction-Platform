from datetime import timedelta
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bids.models import Bid, WatchlistItem
from .models import AuctionLot, AuctionSession, Category, LocationDepot, SaleRequest, SaleRequestDocument
from .pdf_utils import generate_lot_expertise_pdf
from pprint import pformat


def _get_user_lot_states(user, lots):
    """Compute per-lot user bid state ('winning'|'outbid'|None) and watchlisted set."""
    bid_states = {}
    watchlisted_ids = set()
    if not user.is_authenticated:
        return bid_states, watchlisted_ids

    lot_ids = [lot.id for lot in lots]
    if not lot_ids:
        return bid_states, watchlisted_ids

    watchlisted_ids = set(
        WatchlistItem.objects.filter(user=user, lot_id__in=lot_ids).values_list("lot_id", flat=True)
    )
    user_bid_lot_ids = set(
        Bid.objects.filter(bidder=user, lot_id__in=lot_ids).values_list("lot_id", flat=True)
    )
    for lot in lots:
        if lot.id in user_bid_lot_ids:
            if lot.winner_id == user.id:
                bid_states[lot.id] = "winning"
            else:
                bid_states[lot.id] = "outbid"
    return bid_states, watchlisted_ids


def home_view(request):
    """Public landing page matching accueil.png."""
    featured_qs = (
        AuctionLot.objects.select_related("category", "depot")
        .prefetch_related("images")
        .filter(status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON])
        .order_by("-is_featured", "featured_priority", "ends_at")
    )
    featured_lots = list(featured_qs[:4])
    main_featured = featured_lots[0] if featured_lots else None 
    secondary_featured = featured_lots[1:3]
    wide_featured = featured_lots[3] if len(featured_lots) > 3 else None
    home_categories = Category.objects.filter(show_on_home=True).order_by("display_order")[:5]
    active_lots_count = AuctionLot.objects.filter(
        status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON]
    ).count()

    print(main_featured)

    return render(
        request,
        "auctions/home.html",
        {
            "main_featured": main_featured,
            "secondary_featured": secondary_featured,
            "wide_featured": wide_featured,
            "home_categories": home_categories,
            "active_lots_count": active_lots_count,
        },
    )


def lot_list_view(request):
    """Catalog page matching liste-lots-deconnecté.png and liste-lots-connecté.png."""
    now = timezone.now()
    active_session = (
        AuctionSession.objects.filter(status=AuctionSession.Status.LIVE)
        .order_by("closes_at")
        .first()
        or AuctionSession.objects.order_by("-opens_at").first()
    )

    qs = (
        AuctionLot.objects.select_related("category", "depot", "session", "winner")
        .prefetch_related("images")
        .exclude(status=AuctionLot.Status.DRAFT)
    )

    # Filter parameters
    q = request.GET.get("q", "").strip()
    selected_categories = [c for c in request.GET.getlist("category") if c]
    status_filter = request.GET.get("status", "live")
    region_filter = request.GET.get("region", "").strip()
    selected_depots = [d for d in request.GET.getlist("depot") if d]
    date_preset = request.GET.get("date_preset", "").strip()
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    price_min = request.GET.get("price_min", "").strip()
    price_max = request.GET.get("price_max", "").strip()
    sort_by = request.GET.get("sort", "price_asc")

    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(subtitle__icontains=q)
            | Q(lot_code__icontains=q)
            | Q(reference_code__icontains=q)
            | Q(subcategory_badge__icontains=q)
        )

    if selected_categories:
        qs = qs.filter(category__slug__in=selected_categories)

    if status_filter == "live":
        qs = qs.filter(status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON])
    elif status_filter == "upcoming":
        qs = qs.filter(status=AuctionLot.Status.UPCOMING)
    elif status_filter == "closed":
        qs = qs.filter(status__in=[AuctionLot.Status.SOLD, AuctionLot.Status.PAID, AuctionLot.Status.UNSOLD])

    if region_filter:
        qs = qs.filter(depot__region=region_filter)

    if selected_depots:
        qs = qs.filter(depot_id__in=selected_depots)

    if date_preset == "today":
        qs = qs.filter(ends_at__date=now.date())
    elif date_preset == "week":
        qs = qs.filter(ends_at__lte=now + timedelta(days=7), ends_at__gte=now - timedelta(days=1))
    elif date_preset == "month":
        qs = qs.filter(ends_at__lte=now + timedelta(days=31), ends_at__gte=now - timedelta(days=1))

    if date_from:
        qs = qs.filter(ends_at__date__gte=date_from)
    if date_to:
        qs = qs.filter(ends_at__date__lte=date_to)

    try:
        if price_min:
            qs = qs.filter(current_price__gte=Decimal(price_min))
    except InvalidOperation:
        pass
    try:
        if price_max:
            qs = qs.filter(current_price__lte=Decimal(price_max))
    except InvalidOperation:
        pass

    sort_map = {
        "price_asc": ("current_price", "starting_price"),
        "price_desc": ("-current_price", "-starting_price"),
        "ending_soon": ("ends_at",),
        "most_bids": ("-bid_count", "ends_at"),
        "newest": ("-created_at",),
    }
    qs = qs.order_by(*sort_map.get(sort_by, ("current_price",)))

    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    lots_page = list(page_obj.object_list)

    bid_states, watchlisted_ids = _get_user_lot_states(request.user, lots_page)
    lot_rows = [
        {
            "lot": lot,
            "user_bid_state": bid_states.get(lot.id),
            "is_watchlisted": lot.id in watchlisted_ids,
        }
        for lot in lots_page
    ]

    categories_with_counts = Category.objects.annotate(
        live_count=Count(
            "lots",
            filter=Q(lots__status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON]),
        )
    ).order_by("display_order")
    depots_with_counts = LocationDepot.objects.annotate(
        live_count=Count(
            "lots",
            filter=Q(lots__status__in=[AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON]),
        )
    ).order_by("name")
    regions = list(
        LocationDepot.objects.values_list("region", flat=True).distinct().order_by("region")
    )

    params = request.GET.copy()
    params.pop("page", None)

    context = {
        "active_session": active_session,
        "lot_rows": lot_rows,
        "page_obj": page_obj,
        "total_count": paginator.count,
        "categories_with_counts": categories_with_counts,
        "depots_with_counts": depots_with_counts,
        "regions": regions,
        "q": q,
        "selected_categories": selected_categories,
        "status_filter": status_filter,
        "region_filter": region_filter,
        "selected_depots": [str(d) for d in selected_depots],
        "date_preset": date_preset,
        "date_from": date_from,
        "date_to": date_to,
        "price_min": price_min or "0",
        "price_max": price_max or "500000",
        "sort_by": sort_by,
        "query_string": params.urlencode(),
    }

    if request.headers.get("HX-Request"):
        return render(request, "auctions/partials/catalog_results.html", context)
    return render(request, "auctions/lot_list.html", context)


def lot_detail_view(request, lot_code):
    """Lot detail & live bidding page matching detail-lot-deconnecté.png & detail-lot-connecté.png."""
    lot = get_object_or_404(
        AuctionLot.objects.select_related("category", "depot", "session", "winner", "seller")
        .prefetch_related("images", "specifications"),
        lot_code=lot_code,
    )
    images = list(lot.images.all())
    bids = list(lot.bids.select_related("bidder").order_by("-amount", "-created_at")[:15])
    is_watchlisted = False
    user_bid_state = None
    if request.user.is_authenticated:
        is_watchlisted = WatchlistItem.objects.filter(user=request.user, lot=lot).exists()
        if lot.bids.filter(bidder=request.user).exists():
            user_bid_state = "winning" if lot.winner_id == request.user.id else "outbid"

    return render(
        request,
        "auctions/lot_detail.html",
        {
            "lot": lot,
            "images": images,
            "bids": bids,
            "is_watchlisted": is_watchlisted,
            "user_bid_state": user_bid_state,
        },
    )


def lot_expertise_pdf_view(request, lot_code):
    """Downloadable PDF technical expertise report."""
    lot = get_object_or_404(
        AuctionLot.objects.select_related("category", "depot").prefetch_related("specifications"),
        lot_code=lot_code,
    )
    if lot.expertise_pdf:
        return HttpResponse(lot.expertise_pdf.read(), content_type="application/pdf")

    pdf_bytes = generate_lot_expertise_pdf(lot)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    safe_name = lot.lot_code.replace("#", "").replace(" ", "_")
    response["Content-Disposition"] = f'attachment; filename="expertise_{safe_name}.pdf"'
    return response


def sale_request_create_view(request):
    """Demande de Mise en Vente aux Enchères (demande-vente.png)."""
    if request.method == "POST":
        action = request.POST.get("action", "submit")
        status_val = SaleRequest.Status.DRAFT if action == "draft" else SaleRequest.Status.SUBMITTED
        sale_req = SaleRequest.objects.create(
            user=request.user if request.user.is_authenticated else None,
            target_administration=request.POST.get("target_administration", "Délégation des Domaines de l'État - Rabat"),
            legal_source=request.POST.get("legal_source", "Réforme administrative"),
            dossier_reference=request.POST.get("dossier_reference", "").strip() or "PV-AUTO-2026",
            decision_date=request.POST.get("decision_date") or None,
            requester_name=request.POST.get("requester_name", "").strip(),
            requester_cin_ice=request.POST.get("requester_cin_ice", "").strip(),
            requester_phone=request.POST.get("requester_phone", "").strip(),
            requester_email=request.POST.get("requester_email", "").strip(),
            categories=request.POST.getlist("categories"),
            storage_location=request.POST.get("storage_location", "").strip(),
            description=request.POST.get("description", "").strip(),
            status=status_val,
        )
        for f in request.FILES.getlist("documents"):
            SaleRequestDocument.objects.create(sale_request=sale_req, file=f)

        if status_val == SaleRequest.Status.DRAFT:
            messages.info(request, f"Brouillon enregistré (Réf: {sale_req.dossier_reference}).")
        else:
            messages.success(
                request,
                f"Demande de mise en vente soumise avec succès (Dossier {sale_req.dossier_reference}). Nos services vous contacteront après examen.",
            )
        return redirect("sale_request_create")

    return render(request, "auctions/sale_request.html")


def static_page_view(request, page_key):
    """Serve complete informational pages for all navbar & footer links."""
    pages = {
        "faq": ("Foire aux Questions & Guide de Participation", "auctions/pages/faq.html"),
        "contact": ("Contact & Délégations Régionales", "auctions/pages/contact.html"),
        "legal": ("Mentions Légales", "auctions/pages/legal.html"),
        "terms": ("Conditions Générales d'Adhésion et d'Enchères", "auctions/pages/terms.html"),
        "payment_info": ("Paiement Sécurisé TGR / CMI & Cautions", "auctions/pages/payment_info.html"),
        "sitemap": ("Plan du site", "auctions/pages/sitemap.html"),
    }
    title, template = pages[page_key]
    if page_key == "contact" and request.method == "POST":
        messages.success(request, "Votre message a bien été transmis à la Direction des Domaines de l'État.")
        return redirect("contact")
    return render(request, template, {"page_title": title})
