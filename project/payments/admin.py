from django.contrib import admin
from .models import DepositHold, Order, PlatformSettings


@admin.register(DepositHold)
class DepositHoldAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "lot", "amount", "method", "status", "created_at")
    list_filter = ("status", "method")
    search_fields = ("reference", "user__email", "lot__lot_code")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "lot", "buyer", "winning_amount", "net_total", "payment_method", "payment_status", "paid_at")
    list_filter = ("payment_status", "payment_method")
    search_fields = ("order_number", "lot__lot_code", "buyer__email", "agency_reference_code")


@admin.register(PlatformSettings)
class PlatformSettingsAdmin(admin.ModelAdmin):
    list_display = ("default_adjudication_fee_percent", "default_deposit_percent", "anti_sniping_extension_seconds")
