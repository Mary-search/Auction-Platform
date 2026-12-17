from datetime import timedelta
from django import forms
from django.utils import timezone
from .models import AuctionLot, Category, LocationDepot


class SellerLotForm(forms.ModelForm):
    """Create / Edit AuctionLot form supporting starting, reserve, buy-now, duration & category."""

    DURATION_CHOICES = [
        ("24", "24 heures (1 jour)"),
        ("72", "72 heures (3 jours)"),
        ("168", "7 jours (1 semaine)"),
        ("336", "14 jours (2 semaines)"),
        ("custom", "Dates personnalisées"),
    ]

    duration_preset = forms.ChoiceField(
        choices=DURATION_CHOICES,
        initial="72",
        required=False,
        label="Durée de l'enchère",
    )
    custom_starts_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        label="Début personnalisé",
    )
    custom_ends_at = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
        label="Clôture personnalisée",
    )

    class Meta:
        model = AuctionLot
        fields = [
            "title",
            "subtitle",
            "category",
            "subcategory_badge",
            "depot",
            "condition_label",
            "starting_price",
            "reserve_price",
            "buy_now_price",
            "min_increment",
            "deposit_percent",
            "description",
            "delivery_conditions",
            "expertise_pdf",
            "status",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.order_by("display_order", "name")
        self.fields["depot"].queryset = LocationDepot.objects.order_by("name")
        self.fields["depot"].required = False
        self.fields["reserve_price"].required = False
        self.fields["buy_now_price"].required = False
        self.fields["expertise_pdf"].required = False
        self.fields["status"].choices = [
            (AuctionLot.Status.LIVE, "Publier immédiatement (En direct)"),
            (AuctionLot.Status.UPCOMING, "Programmer (À venir)"),
            (AuctionLot.Status.DRAFT, "Enregistrer comme brouillon"),
        ]

    def clean(self):
        cleaned = super().clean()
        starting = cleaned.get("starting_price")
        reserve = cleaned.get("reserve_price")
        buy_now = cleaned.get("buy_now_price")

        if starting is not None and starting <= 0:
            self.add_error("starting_price", "La mise à prix doit être supérieure à 0 MAD.")
        if reserve is not None and starting is not None and reserve < starting:
            self.add_error("reserve_price", "Le prix de réserve ne peut pas être inférieur à la mise à prix.")
        if buy_now is not None and starting is not None and buy_now <= starting:
            self.add_error("buy_now_price", "Le prix d'achat immédiat doit être supérieur à la mise à prix.")

        preset = cleaned.get("duration_preset") or "72"
        now = timezone.now()
        if preset == "custom":
            s_at = cleaned.get("custom_starts_at")
            e_at = cleaned.get("custom_ends_at")
            if not s_at or not e_at:
                self.add_error("custom_ends_at", "Veuillez renseigner les dates de début et de clôture.")
            elif e_at <= s_at:
                self.add_error("custom_ends_at", "La date de clôture doit être postérieure au début.")
            else:
                cleaned["computed_starts_at"] = s_at
                cleaned["computed_ends_at"] = e_at
        else:
            hours = int(preset)
            if cleaned.get("status") == AuctionLot.Status.UPCOMING:
                cleaned["computed_starts_at"] = now + timedelta(days=1)
                cleaned["computed_ends_at"] = now + timedelta(days=1, hours=hours)
            else:
                cleaned["computed_starts_at"] = now
                cleaned["computed_ends_at"] = now + timedelta(hours=hours)

        return cleaned
