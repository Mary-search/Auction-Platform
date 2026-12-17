from django.urls import path
from . import views

urlpatterns = [
    path("miser/<str:lot_code>/", views.place_bid_view, name="place_bid"),
    path("auto-bid/<str:lot_code>/", views.configure_auto_bid_view, name="configure_auto_bid"),
    path("auto-bid/<str:lot_code>/desactiver/", views.disable_auto_bid_view, name="disable_auto_bid"),
    path("etat/<str:lot_code>/", views.lot_live_state_view, name="lot_live_state"),
    path("favori/<str:lot_code>/", views.toggle_watchlist_view, name="toggle_watchlist"),
]
