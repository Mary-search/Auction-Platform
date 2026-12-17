from django.conf import settings
from django.db import models


class Bid(models.Model):
    """Individual bid placed on an AuctionLot."""

    lot = models.ForeignKey(
        "auctions.AuctionLot", on_delete=models.CASCADE, related_name="bids"
    )
    bidder = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bids"
    )
    amount = models.DecimalField("Montant de l'offre (MAD)", max_digits=14, decimal_places=2)
    deposit_required = models.DecimalField("Caution proportionnelle (MAD)", max_digits=14, decimal_places=2)
    is_winning = models.BooleanField(default=False)
    is_auto = models.BooleanField("Offre automatique", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Enchère"
        verbose_name_plural = "Enchères"
        ordering = ["-amount", "-created_at"]

    def __str__(self):
        return f"{self.lot.lot_code} — {self.amount} MAD ({self.bidder})"


class WatchlistItem(models.Model):
    """User's saved/favorited auction lot (Favoris)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="watchlist"
    )
    lot = models.ForeignKey(
        "auctions.AuctionLot", on_delete=models.CASCADE, related_name="watchlisted_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Favori"
        verbose_name_plural = "Favoris"
        constraints = [
            models.UniqueConstraint(fields=["user", "lot"], name="unique_user_lot_watchlist")
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} ♥ {self.lot.lot_code}"


class Notification(models.Model):
    """In-app notifications (Outbid alerts, Deposit confirmations, Won/Lost notices)."""

    class NotifType(models.TextChoices):
        OUTBID = "OUTBID", "Enchère surpassée"
        CAUTION_VALIDATED = "CAUTION_VALIDATED", "Caution validée"
        LOT_WON = "LOT_WON", "Lot remporté"
        LOT_LOST = "LOT_LOST", "Enchère clôturée"
        ACCOUNT_VERIFIED = "ACCOUNT_VERIFIED", "Inscription validée"
        SYSTEM = "SYSTEM", "Système"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    notif_type = models.CharField(
        max_length=30, choices=NotifType.choices, default=NotifType.SYSTEM
    )
    title = models.CharField(max_length=150)
    message = models.TextField()
    lot = models.ForeignKey(
        "auctions.AuctionLot", on_delete=models.SET_NULL, null=True, blank=True
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.notif_type}] {self.title} -> {self.user}"


class AutoBidConfig(models.Model):
    """Automatic proxy-bidding agent configuration for a user on a specific lot."""

    lot = models.ForeignKey(
        "auctions.AuctionLot", on_delete=models.CASCADE, related_name="auto_bids"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="auto_bids"
    )
    max_amount = models.DecimalField("Plafond maximum (MAD)", max_digits=14, decimal_places=2)
    is_active = models.BooleanField("Agent actif", default=True)
    exceeded_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Agent Auto-Bid"
        verbose_name_plural = "Agents Auto-Bid"
        constraints = [
            models.UniqueConstraint(fields=["user", "lot"], name="unique_user_lot_autobid")
        ]
        ordering = ["-updated_at"]

    def __str__(self):
        state = "Actif" if self.is_active else "Inactif"
        return f"{self.user} -> {self.lot.lot_code} (max {self.max_amount} MAD, {state})"
