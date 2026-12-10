from django.contrib import admin
from .models import Bid, Notification, WatchlistItem


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ("lot", "bidder", "amount", "deposit_required", "is_winning", "created_at")
    list_filter = ("is_winning", "created_at")
    search_fields = ("lot__lot_code", "bidder__email")


@admin.register(WatchlistItem)
class WatchlistItemAdmin(admin.ModelAdmin):
    list_display = ("user", "lot", "created_at")
    search_fields = ("user__email", "lot__lot_code")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "notif_type", "title", "is_read", "created_at")
    list_filter = ("notif_type", "is_read")
    search_fields = ("user__email", "title", "message")
