from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("lots/", views.lot_list_view, name="lot_list"),
    path("lots/<str:lot_code>/", views.lot_detail_view, name="lot_detail"),
    path("lots/<str:lot_code>/expertise.pdf", views.lot_expertise_pdf_view, name="lot_expertise_pdf"),
    path("demande-vente/", views.sale_request_create_view, name="sale_request_create"),
    path("faq/", views.static_page_view, {"page_key": "faq"}, name="faq"),
    path("contact/", views.static_page_view, {"page_key": "contact"}, name="contact"),
    path("mentions-legales/", views.static_page_view, {"page_key": "legal"}, name="legal_notice"),
    path("conditions-generales/", views.static_page_view, {"page_key": "terms"}, name="terms"),
    path("paiement-securise/", views.static_page_view, {"page_key": "payment_info"}, name="payment_info"),
    path("plan-du-site/", views.static_page_view, {"page_key": "sitemap"}, name="sitemap"),
    path("compte/mes-ventes/", views.seller_lots_view, name="seller_lots"),
    path("compte/mes-ventes/nouveau-lot/", views.seller_lot_create_view, name="seller_lot_create"),
    path("compte/mes-ventes/<str:lot_code>/modifier/", views.seller_lot_edit_view, name="seller_lot_edit"),
]
