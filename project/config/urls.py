from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import redirect, render
from django.urls import include, path

from bids.views import notifications_mark_read_view


def _foundation_placeholder(request, *args, **kwargs):
    return render(request, "foundation_check.html")


def _set_language(request, code):
    if code in ("fr", "ar"):
        request.session["ui_lang"] = code
    next_url = request.GET.get("next") or "/"
    return redirect(next_url)


urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("auctions.urls")),
    path("lang/<str:code>/", _set_language, name="set_language"),

    # Accounts (Phase 3b)
    path("comptes/", include("accounts.urls")),

    # Dashboard (Phase 3b profile + Phase 3d user features)
    path("compte/", include("dashboard.urls")),
    path("compte/lots-remportes/<str:lot_code>/reglement/", _foundation_placeholder, name="lot_checkout"),
    path("compte/paiements/<int:order_id>/recu/", _foundation_placeholder, name="payment_receipt"),

    # Bidding & Notifications
    path("encheres/", include("bids.urls")),
    path("notifications/tout-lire/", notifications_mark_read_view, name="notifications_mark_read"),

    # Sovereign Admin Portal (Phase 3f)
    path("portail-admin/biens/", _foundation_placeholder, name="admin_assets_list"),
    path("portail-admin/lots/", _foundation_placeholder, name="admin_lots_list"),
    path("portail-admin/seances/", _foundation_placeholder, name="admin_sessions_list"),
    path("portail-admin/restitutions/", _foundation_placeholder, name="admin_restitutions"),
    path("portail-admin/rapports/", _foundation_placeholder, name="admin_reports"),
    path("portail-admin/parametres/", _foundation_placeholder, name="admin_settings"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
