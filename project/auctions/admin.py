from django.contrib import admin
from .models import (
    Asset,
    AssetAttachment,
    AuctionLot,
    AuctionSession,
    Category,
    LocationDepot,
    LotImage,
    LotSpecification,
    SaleRequest,
    SaleRequestDocument,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "badge_label", "display_order", "show_on_home")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(LocationDepot)
class LocationDepotAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "region")
    list_filter = ("region", "city")


class AssetAttachmentInline(admin.TabularInline):
    model = AssetAttachment
    extra = 0


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ("inventory_code", "designation", "category", "legal_origin", "disposition_status", "estimated_value")
    list_filter = ("disposition_status", "category", "legal_origin", "condition")
    search_fields = ("inventory_code", "designation", "pv_number", "serial_or_model_ref")
    inlines = [AssetAttachmentInline]


@admin.register(AuctionSession)
class AuctionSessionAdmin(admin.ModelAdmin):
    list_display = ("session_code", "tgr_reference", "title", "status", "mode", "opens_at", "closes_at")
    list_filter = ("status", "mode")
    search_fields = ("session_code", "tgr_reference", "title")


class LotImageInline(admin.TabularInline):
    model = LotImage
    extra = 1


class LotSpecificationInline(admin.TabularInline):
    model = LotSpecification
    extra = 2


@admin.register(AuctionLot)
class AuctionLotAdmin(admin.ModelAdmin):
    list_display = ("lot_code", "title", "session", "category", "starting_price", "current_price", "bid_count", "status", "ends_at")
    list_filter = ("status", "category", "session", "is_featured")
    search_fields = ("lot_code", "title", "subtitle")
    filter_horizontal = ("assets",)
    inlines = [LotImageInline, LotSpecificationInline]


class SaleRequestDocumentInline(admin.TabularInline):
    model = SaleRequestDocument
    extra = 0


@admin.register(SaleRequest)
class SaleRequestAdmin(admin.ModelAdmin):
    list_display = ("dossier_reference", "requester_name", "target_administration", "legal_source", "status", "created_at")
    list_filter = ("status", "legal_source", "target_administration")
    search_fields = ("dossier_reference", "requester_name", "requester_cin_ice", "requester_email")
    inlines = [SaleRequestDocumentInline]
