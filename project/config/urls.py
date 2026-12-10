from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import redirect, render
from django.urls import include, path

from accounts.views import profile_settings_view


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
    path("compte/", _foundation_placeholder, name="account_dashboard"),
    path("compte/informations/", profile_settings_view, name="account_profile"),
    path("compte/paiements/", _foundation_placeholder, name="account_payments"),
    path("compte/lots-remportes/", _foundation_placeholder, name="account_won_lots"),
    path("compte/offres/", _foundation_placeholder, name="account_bids"),
    path("compte/documents/", _foundation_placeholder, name="account_documents"),
    path("compte/favoris/", _foundation_placeholder, name="account_watchlist"),
    path("compte/aide/", _foundation_placeholder, name="account_help"),

    # Bidding & Notifications (Phase 3c / 3d)
    path("encheres/miser/<str:lot_code>/", _foundation_placeholder, name="place_bid"),
    path("encheres/favori/<str:lot_code>/", _foundation_placeholder, name="toggle_watchlist"),
    path("notifications/tout-lire/", _foundation_placeholder, name="notifications_mark_read"),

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
