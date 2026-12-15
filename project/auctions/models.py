from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone


class Category(models.Model):
    """Nomenclature domaniale category (e.g. Véhicules, Matériel réformé, Bijoux)."""

    name = models.CharField("Nom (FR)", max_length=120)
    name_ar = models.CharField("Nom (AR)", max_length=120, blank=True)
    slug = models.SlugField(unique=True)
    badge_label = models.CharField("Badge court", max_length=50, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    show_on_home = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class LocationDepot(models.Model):
    """State storage depot / Parc DDE."""

    name = models.CharField(max_length=120)
    region = models.CharField(max_length=120)
    city = models.CharField(max_length=80)
    address = models.TextField(blank=True)

    class Meta:
        verbose_name = "Dépôt / Parc DDE"
        verbose_name_plural = "Dépôts / Parcs DDE"
        ordering = ["city", "name"]

    def __str__(self):
        return self.name


class Asset(models.Model):
    """Individual seized, reformed, or abandoned state asset (Bien / Actif)."""

    class LegalOrigin(models.TextChoices):
        SAISIE_JUDICIAIRE = "SAISIE_JUDICIAIRE", "Saisie Judiciaire"
        REFORME_ADMIN = "REFORME_ADMIN", "Réforme Administrative"
        SAISIE_DOUANIERE = "SAISIE_DOUANIERE", "Saisie Douanière (ADII)"
        SUCCESSION_DESHERENCE = "SUCCESSION_DESHERENCE", "Succession en Déshérence"
        BIEN_ABANDONNE = "BIEN_ABANDONNE", "Bien abandonné / Épave"
        CONFISCATION = "CONFISCATION", "Confiscation judiciaire"

    class Condition(models.TextChoices):
        NEUF = "NEUF", "Neuf / Scellé intact"
        BON_ETAT = "BON_ETAT", "Bon état fonctionnel"
        USAGE_NORMAL = "USAGE_NORMAL", "État d'usage normal"
        ENDOMMAGE = "ENDOMMAGE", "Endommagé / Réparable"
        INAPTE = "INAPTE", "Inapte / Hors d'usage"

    class DispositionStatus(models.TextChoices):
        ELIGIBLE_VENTE = "ELIGIBLE_VENTE", "Éligible Vente aux Enchères"
        EN_LOT = "EN_LOT", "Affecté à un lot"
        RESTITUTION = "RESTITUTION", "Restitution (Mainlevée)"
        REFORME = "REFORME", "Réformé / Déclassement"
        SERVICE_PUBLIC = "SERVICE_PUBLIC", "Service Public de l'État"
        ADJUGE_ATTENTE_ENLEVEMENT = "ADJUGE_ATTENTE_ENLEVEMENT", "Adjugé - Attente Enlèvement"
        ADJUGE_ENLEVE = "ADJUGE_ENLEVE", "Adjugé - Enlevé (Clôturé)"
        BROUILLON = "BROUILLON", "Brouillon"

    inventory_code = models.CharField("N° Inventaire / Scellé", max_length=50, unique=True)
    designation = models.CharField("Désignation complète", max_length=255)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="assets")
    subcategory_label = models.CharField("Sous-catégorie", max_length=100, blank=True)
    quantity_unit = models.CharField("Quantité & Unité", max_length=80, default="1 unité")
    legal_origin = models.CharField(
        "Origine Juridique",
        max_length=40,
        choices=LegalOrigin.choices,
        default=LegalOrigin.REFORME_ADMIN,
    )
    legal_origin_detail = models.CharField("Précision origine (Tribunal / PV)", max_length=150, blank=True)
    pv_number = models.CharField("N° PV de Saisie", max_length=80, blank=True)
    entry_date = models.DateField("Date d'entrée en dépôt", null=True, blank=True)
    depot = models.ForeignKey(
        LocationDepot, on_delete=models.SET_NULL, null=True, blank=True, related_name="assets"
    )
    storage_location_detail = models.CharField("Emplacement précis", max_length=120, blank=True)
    condition = models.CharField(
        "État physique",
        max_length=30,
        choices=Condition.choices,
        default=Condition.BON_ETAT,
    )
    brand = models.CharField("Marque / Fabricant", max_length=100, blank=True)
    serial_or_model_ref = models.CharField("N° de Série / Immatriculation", max_length=120, blank=True)
    dimensions_specs = models.CharField("Dimensions / Spécifications", max_length=255, blank=True)
    description = models.TextField("Description détaillée", blank=True)
    estimated_value = models.DecimalField("Valeur estimative (MAD)", max_digits=14, decimal_places=2, default=0)
    disposition_status = models.CharField(
        "Statut & Disposition",
        max_length=35,
        choices=DispositionStatus.choices,
        default=DispositionStatus.ELIGIBLE_VENTE,
    )
    primary_image = models.ImageField(upload_to="assets/", blank=True, null=True)
    adjudicataire_info = models.CharField("Adjudicataire / Réf sortie", max_length=255, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Bien / Actif"
        verbose_name_plural = "Biens / Actifs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.inventory_code} — {self.designation}"


class AssetAttachment(models.Model):
    """Photos and scanned supporting documents attached to an Asset."""

    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="asset_attachments/")
    is_image = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)


class AuctionSession(models.Model):
    """Scheduled official auction session (Séance d'Adjudication)."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Brouillon"
        SCHEDULED = "SCHEDULED", "Programmée"
        LIVE = "LIVE", "En Direct"
        CLOSED = "CLOSED", "Clôturée"
        AWARDED = "AWARDED", "Adjugée"
        UNSOLD = "UNSOLD", "Infructueuse"

    class Mode(models.TextChoices):
        ONLINE = "ONLINE", "Enchère en ligne"
        HYBRID = "HYBRID", "Salle & Digital"
        IN_PERSON = "IN_PERSON", "En salle officielle"

    session_code = models.CharField("N° de Séance", max_length=60, unique=True)
    tgr_reference = models.CharField("Référence TGR", max_length=80, blank=True)
    title = models.CharField("Intitulé officiel", max_length=255)
    location_summary = models.CharField("Lieu / Dépôts", max_length=150, default="Parc DDE, Rabat & Casablanca")
    opens_at = models.DateTimeField("Date & heure d'ouverture")
    closes_at = models.DateTimeField("Date & heure de clôture")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    mode = models.CharField(max_length=20, choices=Mode.choices, default=Mode.ONLINE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Séance d'enchères"
        verbose_name_plural = "Séances d'enchères"
        ordering = ["-opens_at"]

    def __str__(self):
        return f"{self.session_code} — {self.title}"


class AuctionLot(models.Model):
    """Auctionable lot bundling one or more assets."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Brouillon"
        UPCOMING = "UPCOMING", "À venir"
        LIVE = "LIVE", "En cours (En direct)"
        ENDING_SOON = "ENDING_SOON", "Clôture imminente"
        SOLD = "SOLD", "Fructueux (Adjugé)"
        PAID = "PAID", "Fructueux (Payé)"
        UNSOLD = "UNSOLD", "Infructueux"
        CANCELLED = "CANCELLED", "Annulé"

    lot_code = models.CharField("N° de Lot", max_length=50, unique=True)
    session = models.ForeignKey(
        AuctionSession, on_delete=models.SET_NULL, null=True, blank=True, related_name="lots"
    )
    session_order = models.PositiveIntegerField(default=1)
    assets = models.ManyToManyField(Asset, blank=True, related_name="lots")
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_lots",
    )
    title = models.CharField("Titre du lot", max_length=255)
    subtitle = models.CharField("Sous-titre / Organisme", max_length=255, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="lots")
    subcategory_badge = models.CharField("Badge sous-catégorie", max_length=80, blank=True)
    depot = models.ForeignKey(
        LocationDepot, on_delete=models.SET_NULL, null=True, blank=True, related_name="lots"
    )
    reference_code = models.CharField("Référence dépôt", max_length=60, blank=True)
    condition_label = models.CharField("État", max_length=60, default="Très Bon")
    condition_tone = models.CharField(
        max_length=20,
        choices=[("green", "Vert"), ("amber", "Ambre"), ("slate", "Gris")],
        default="green",
    )

    starting_price = models.DecimalField("Mise à prix (MAD)", max_digits=14, decimal_places=2)
    reserve_price = models.DecimalField(
        "Prix de réserve domanial (MAD)", max_digits=14, decimal_places=2, null=True, blank=True
    )
    buy_now_price = models.DecimalField(
        "Prix d'achat immédiat (MAD)", max_digits=14, decimal_places=2, null=True, blank=True
    )
    current_price = models.DecimalField("Offre actuelle (MAD)", max_digits=14, decimal_places=2, default=0)
    min_increment = models.DecimalField("Pas d'enchère minimal (MAD)", max_digits=12, decimal_places=2, default=1000)
    deposit_percent = models.DecimalField("Caution (%)", max_digits=5, decimal_places=2, default=10)
    bid_count = models.PositiveIntegerField(default=0)

    starts_at = models.DateTimeField("Début de l'enchère")
    ends_at = models.DateTimeField("Clôture des offres")
    ends_delta = models.DurationField("Durée avant la fin de l'enchère", null=True,blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.LIVE)
    unsold_reason = models.CharField("Motif d'échec", max_length=255, blank=True)
    winner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="won_lots",
    )

    description = models.TextField("Description détaillée", blank=True)
    delivery_conditions = models.TextField("Conditions particulières de délivrance", blank=True)
    expertise_pdf = models.FileField(upload_to="expertise_pdfs/", blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    featured_priority = models.PositiveIntegerField(default=0)
    summary_specs = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lot d'adjudication"
        verbose_name_plural = "Lots d'adjudication"
        ordering = ["-is_featured", "ends_at"]

    def __str__(self):
        return f"{self.lot_code} — {self.title}"

    @property
    def display_price(self):
        return self.current_price if self.current_price > 0 else self.starting_price

    @property
    def next_minimum_bid(self):
        if self.bid_count == 0 and self.current_price <= 0:
            return self.starting_price
        base = self.current_price if self.current_price > 0 else self.starting_price
        return base + self.min_increment

    def compute_deposit(self, amount: Decimal) -> Decimal:
        return (Decimal(amount) * self.deposit_percent / Decimal("100")).quantize(Decimal("1"))

    @property
    def next_minimum_deposit(self):
        return self.compute_deposit(self.next_minimum_bid)

    @property
    def is_open_for_bidding(self):
        now = timezone.now()
        return (
            self.status in (self.Status.LIVE, self.Status.ENDING_SOON)
            and self.starts_at <= now < self.ends_at
        )

    @property
    def primary_image_url(self):
        img = self.images.filter(is_primary=True).first() or self.images.first()
        if img and img.image:
            return img.image.url
        return None


class LotImage(models.Model):
    """Gallery image for an AuctionLot."""

    lot = models.ForeignKey(AuctionLot, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="lots/")
    display_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_primary", "display_order", "id"]


class LotSpecification(models.Model):
    """Dynamic technical specification key-value row for an AuctionLot."""

    lot = models.ForeignKey(AuctionLot, on_delete=models.CASCADE, related_name="specifications")
    label = models.CharField(max_length=120)
    value = models.CharField(max_length=255)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"{self.label}: {self.value}"


class SaleRequest(models.Model):
    """Submission from citizens or public administrations to auction assets (demande-vente.png)."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Brouillon"
        SUBMITTED = "SUBMITTED", "Soumise"
        UNDER_REVIEW = "UNDER_REVIEW", "En cours d'examen"
        APPROVED = "APPROVED", "Validée"
        REJECTED = "REJECTED", "Rejetée"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="sale_requests"
    )
    target_administration = models.CharField("Administration destinataire", max_length=150)
    legal_source = models.CharField("Source / Origine des produits", max_length=100)
    dossier_reference = models.CharField("Référence du dossier / PV", max_length=100)
    decision_date = models.DateField("Date de la décision", null=True, blank=True)

    requester_name = models.CharField("Nom complet / Raison sociale", max_length=200)
    requester_cin_ice = models.CharField("CIN / ICE", max_length=50)
    requester_phone = models.CharField("Téléphone", max_length=30)
    requester_email = models.EmailField("Email")

    categories = models.JSONField(default=list)
    storage_location = models.CharField("Lieu de stockage", max_length=255)
    description = models.TextField("Description détaillée")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Demande de mise en vente"
        verbose_name_plural = "Demandes de mise en vente"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.dossier_reference} — {self.requester_name}"


class SaleRequestDocument(models.Model):
    """Supporting files uploaded with a SaleRequest."""

    sale_request = models.ForeignKey(SaleRequest, on_delete=models.CASCADE, related_name="documents")
    file = models.FileField(upload_to="sale_requests/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
