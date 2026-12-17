from datetime import timedelta
from decimal import Decimal, InvalidOperation
import json
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bids.models import AutoBidConfig, Bid, WatchlistItem
from bids.services import sync_auction_states
from .forms import SellerLotForm
from .models import (
    AuctionLot,
    AuctionSession,
    Category,
    LocationDepot,
    LotImage,
    LotSpecification,
    SaleRequest,
    SaleRequestDocument,
)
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
    sync_auction_states()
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
    sync_auction_states()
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
    sync_auction_states()
    lot = get_object_or_404(
        AuctionLot.objects.select_related("category", "depot", "session", "winner", "seller")
        .prefetch_related("images", "specifications"),
        lot_code=lot_code,
    )
    images = list(lot.images.all())
    bids = list(
        lot.bids.select_related(
            "bidder",
            "bidder__individual_profile",
            "bidder__company_profile",
        ).order_by("-amount", "-created_at")[:15]
    )
    is_watchlisted = False
    user_bid_state = None
    user_auto_bid = None
    if request.user.is_authenticated:
        is_watchlisted = WatchlistItem.objects.filter(user=request.user, lot=lot).exists()
        user_auto_bid = AutoBidConfig.objects.filter(user=request.user, lot=lot).first()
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
            "user_auto_bid": user_auto_bid,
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


@login_required
def seller_lots_view(request):
    """Seller workspace: manage created AuctionLots and submitted SaleRequests."""
    sync_auction_states()
    my_lots = list(
        AuctionLot.objects.filter(seller=request.user)
        .select_related("category", "depot", "winner")
        .prefetch_related("images")
        .order_by("-created_at")
    )
    my_requests = list(
        SaleRequest.objects.filter(user=request.user).order_by("-created_at")
    )
    return render(
        request,
        "auctions/seller_lots.html",
        {
            "dash_nav": "seller",
            "my_lots": my_lots,
            "my_requests": my_requests,
        },
    )


def _save_lot_specs_and_images(request, lot: AuctionLot):
    """Persist dynamic specifications and multiple uploaded images for a lot."""
    spec_labels = request.POST.getlist("spec_label")
    spec_values = request.POST.getlist("spec_value")
    if spec_labels or spec_values:
        lot.specifications.all().delete()
        summary_specs = []
        for idx, (lbl, val) in enumerate(zip(spec_labels, spec_values), start=1):
            lbl_s, val_s = lbl.strip(), val.strip()
            if lbl_s and val_s:
                LotSpecification.objects.create(lot=lot, label=lbl_s, value=val_s, display_order=idx)
                if len(summary_specs) < 3:
                    summary_specs.append({"label": lbl_s, "value": val_s, "tone": "slate"})
        if summary_specs:
            lot.summary_specs = summary_specs
            lot.save(update_fields=["summary_specs"])

    uploaded_images = request.FILES.getlist("images")
    has_primary = lot.images.filter(is_primary=True).exists()
    existing_count = lot.images.count()
    for i, img_file in enumerate(uploaded_images):
        LotImage.objects.create(
            lot=lot,
            image=img_file,
            display_order=existing_count + i + 1,
            is_primary=(not has_primary and i == 0),
        )


@login_required
@transaction.atomic
def seller_lot_create_view(request):
    """Create a new AuctionLot with multiple images, reserve, buy-now, duration & specs."""
    form = SellerLotForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        lot = form.save(commit=False)
        lot.seller = request.user
        lot.lot_code = f"LOT-{timezone.now().strftime('%Y')}-{uuid.uuid4().hex[:5].upper()}"
        lot.starts_at = form.cleaned_data["computed_starts_at"]
        lot.ends_at = form.cleaned_data["computed_ends_at"]
        lot.current_price = Decimal("0")
        lot.save()

        _save_lot_specs_and_images(request, lot)
        messages.success(request, f"Lot {lot.lot_code} créé avec succès !")
        return redirect("seller_lots")

    return render(
        request,
        "auctions/seller_lot_form.html",
        {
            "dash_nav": "seller",
            "form": form,
            "is_edit": False,
            "specs_json": json.dumps([
                {"label": "Marque / Modèle", "value": ""},
                {"label": "État Général", "value": ""},
                {"label": "Localisation", "value": ""},
            ]),
        },
    )


@login_required
@transaction.atomic
def seller_lot_edit_view(request, lot_code):
    """Edit an existing AuctionLot owned by the seller (or staff admin)."""
    qs = AuctionLot.objects.all()
    if not (request.user.is_staff_admin or request.user.is_staff):
        qs = qs.filter(seller=request.user)
    lot = get_object_or_404(qs, lot_code=lot_code)

    form = SellerLotForm(request.POST or None, request.FILES or None, instance=lot)
    if request.method == "POST" and form.is_valid():
        updated_lot = form.save(commit=False)
        if lot.bid_count == 0:
            updated_lot.starts_at = form.cleaned_data["computed_starts_at"]
            updated_lot.ends_at = form.cleaned_data["computed_ends_at"]
        updated_lot.save()

        # Optional delete selected existing images
        del_ids = request.POST.getlist("delete_images")
        if del_ids:
            lot.images.filter(id__in=del_ids).delete()
            if not lot.images.filter(is_primary=True).exists():
                first_img = lot.images.first()
                if first_img:
                    first_img.is_primary = True
                    first_img.save(update_fields=["is_primary"])

        _save_lot_specs_and_images(request, lot)
        messages.success(request, f"Lot {lot.lot_code} mis à jour.")
        return redirect("seller_lots")

    specs = list(lot.specifications.values("label", "value")) or [
        {"label": "Marque / Modèle", "value": ""},
        {"label": "État Général", "value": lot.condition_label},
    ]
    return render(
        request,
        "auctions/seller_lot_form.html",
        {
            "dash_nav": "seller",
            "form": form,
            "lot": lot,
            "is_edit": True,
            "specs_json": json.dumps(specs),
            "existing_images": list(lot.images.all()),
        },
    )
