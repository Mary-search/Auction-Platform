from decimal import Decimal
from django.conf import settings
from django.db import models


class DepositHold(models.Model):
    """Validated or locked security deposit (Caution TGR / CMI) for a bidder on a lot."""

    class Method(models.TextChoices):
        TGR = "TGR", "TGR / Consignation"
        CMI = "CMI", "CMI / Carte Bancaire"
        CHEQUE_CERTIFIE = "CHEQUE_CERTIFIE", "Chèque certifié"

    class Status(models.TextChoices):
        LOCKED = "LOCKED", "Consignée"
        RELEASED = "RELEASED", "Libérée"
        APPLIED_TO_ORDER = "APPLIED_TO_ORDER", "Imputée sur règlement"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="deposits"
    )
    lot = models.ForeignKey(
        "auctions.AuctionLot", on_delete=models.CASCADE, related_name="deposits"
    )
    amount = models.DecimalField("Montant caution (MAD)", max_digits=14, decimal_places=2)
    method = models.CharField(max_length=25, choices=Method.choices, default=Method.TGR)
    status = models.CharField(max_length=25, choices=Status.choices, default=Status.LOCKED)
    reference = models.CharField(max_length=80, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Caution"
        verbose_name_plural = "Cautions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} — {self.amount} MAD"


class Order(models.Model):
    """Adjudication settlement order & official receipt (paiement.png)."""

    class PaymentMethod(models.TextChoices):
        CMI_CARD = "CMI_CARD", "Carte Bancaire (CMI)"
        AGENCY_CASH = "AGENCY_CASH", "Paiement en Agence / Espèces (Wafacash, Cash Plus)"

    class PaymentStatus(models.TextChoices):
        PENDING = "PENDING", "En attente de règlement"
        AWAITING_AGENCY_CASH = "AWAITING_AGENCY_CASH", "Référence générée (Délai 48h)"
        PAID = "PAID", "Payé & Validé"
        CANCELLED = "CANCELLED", "Annulé"

    order_number = models.CharField(max_length=50, unique=True)
    lot = models.OneToOneField(
        "auctions.AuctionLot", on_delete=models.PROTECT, related_name="order"
    )
    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders"
    )
    winning_amount = models.DecimalField("Montant d'adjudication (MAD)", max_digits=14, decimal_places=2)
    adjudication_fee = models.DecimalField("Frais d'adjudication (MAD)", max_digits=14, decimal_places=2)
    deposit_credited = models.DecimalField("Caution déjà consignée (MAD)", max_digits=14, decimal_places=2, default=0)
    net_total = models.DecimalField("Total Net à Régler (MAD)", max_digits=14, decimal_places=2)

    payment_method = models.CharField(
        max_length=25, choices=PaymentMethod.choices, default=PaymentMethod.CMI_CARD
    )
    payment_status = models.CharField(
        max_length=30, choices=PaymentStatus.choices, default=PaymentStatus.PENDING
    )
    card_last4 = models.CharField(max_length=4, blank=True)
    card_holder = models.CharField(max_length=150, blank=True)
    agency_reference_code = models.CharField(max_length=60, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Règlement d'adjudication"
        verbose_name_plural = "Règlements d'adjudication"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order_number} — {self.lot.lot_code} ({self.net_total} MAD)"

    @classmethod
    def calculate_totals(cls, winning_amount: Decimal, fee_percent: Decimal, deposit_credited: Decimal):
        winning = Decimal(winning_amount)
        fee = (winning * Decimal(fee_percent) / Decimal("100")).quantize(Decimal("1"))
        dep = Decimal(deposit_credited)
        net = max(Decimal("0"), winning + fee - dep)
        return fee, net


class PlatformSettings(models.Model):
    """Singleton platform configuration editable from Sovereign Admin Settings."""

    default_adjudication_fee_percent = models.DecimalField(
        "Frais d'adjudication par défaut (%)", max_digits=5, decimal_places=2, default=10
    )
    default_deposit_percent = models.DecimalField(
        "Caution par défaut (%)", max_digits=5, decimal_places=2, default=10
    )
    anti_sniping_extension_seconds = models.PositiveIntegerField(
        "Prolongation anti-sniping (secondes)", default=60
    )
    auto_approve_individual_eid = models.BooleanField(
        "Validation automatique Mon e-ID (Particuliers)", default=True
    )
    support_phone = models.CharField(max_length=40, default="+212 (0) 5 37 21 50 00")
    support_email = models.EmailField(default="adjudication.entreprises@finances.gov.ma")

    class Meta:
        verbose_name = "Paramètres de la plateforme"
        verbose_name_plural = "Paramètres de la plateforme"

    def __str__(self):
        return "Configuration Domaine de l'État"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
