from django.contrib import admin
from .models import AutoBidConfig, Bid, Notification, WatchlistItem


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ("lot", "bidder", "amount", "deposit_required", "is_winning", "is_auto", "created_at")
    list_filter = ("is_winning", "is_auto", "created_at")
    search_fields = ("lot__lot_code", "bidder__email")


@admin.register(AutoBidConfig)
class AutoBidConfigAdmin(admin.ModelAdmin):
    list_display = ("lot", "user", "max_amount", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("lot__lot_code", "user__email")


@admin.register(WatchlistItem)
class WatchlistItemAdmin(admin.ModelAdmin):
    list_display = ("user", "lot", "created_at")
    search_fields = ("user__email", "lot__lot_code")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "notif_type", "title", "is_read", "created_at")
    list_filter = ("notif_type", "is_read")
    search_fields = ("user__email", "title", "message")
