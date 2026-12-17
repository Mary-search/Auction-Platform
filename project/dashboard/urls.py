from django.urls import path
from accounts.views import profile_settings_view
from . import views

urlpatterns = [
    path("", views.account_dashboard_view, name="account_dashboard"),
    path("informations/", profile_settings_view, name="account_profile"),
    path("paiements/", views.account_payments_view, name="account_payments"),
    path("lots-remportes/", views.account_won_lots_view, name="account_won_lots"),
    path("offres/", views.account_bids_view, name="account_bids"),
    path("documents/", views.account_documents_view, name="account_documents"),
    path("favoris/", views.account_watchlist_view, name="account_watchlist"),
    path("aide/", views.account_help_view, name="account_help"),
]
