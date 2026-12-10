from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model supporting Individual, Company, and Sovereign Admin accounts."""

    class AccountType(models.TextChoices):
        PARTICULIER = "PARTICULIER", "Particulier"
        ENTREPRISE = "ENTREPRISE", "Entreprise marocaine"
        ADMIN = "ADMIN", "Administration"

    class KYCStatus(models.TextChoices):
        PENDING = "PENDING", "En cours"
        VERIFIED = "VERIFIED", "Vérifié"
        REJECTED = "REJECTED", "Rejeté"

    email = models.EmailField("Adresse e-mail", unique=True)
    account_type = models.CharField(
        max_length=20,
        choices=AccountType.choices,
        default=AccountType.PARTICULIER,
    )
    phone_number = models.CharField("Téléphone mobile", max_length=30, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    kyc_status = models.CharField(
        max_length=20,
        choices=KYCStatus.choices,
        default=KYCStatus.PENDING,
    )
    eid_verified = models.BooleanField("Authentifié Mon e-ID", default=False)
    preferred_language = models.CharField(
        max_length=2,
        choices=[("fr", "Français"), ("ar", "العربية")],
        default="fr",
    )
    is_staff_admin = models.BooleanField("Accès Portail Admin", default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.get_display_name()

    def get_display_name(self):
        if self.account_type == self.AccountType.ENTREPRISE and hasattr(self, "company_profile"):
            return self.company_profile.company_name
        if hasattr(self, "individual_profile"):
            ind = self.individual_profile
            if ind.first_name_fr or ind.last_name_fr:
                return f"{ind.first_name_fr} {ind.last_name_fr}".strip()
        full = f"{self.first_name} {self.last_name}".strip()
        return full or self.email


class IndividualProfile(models.Model):
    """Citizen / resident profile aligned with Mon e-ID / CNIE 2.0 fields."""

    class Gender(models.TextChoices):
        MALE = "M", "Homme (M)"
        FEMALE = "F", "Femme (F)"

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="individual_profile"
    )
    document_type = models.CharField(max_length=60, default="CNIE 2.0 (Biométrique)")
    cnie_number = models.CharField("N° Carte Nationale", max_length=30, blank=True)
    first_name_fr = models.CharField("Prénom (FR)", max_length=100, blank=True)
    last_name_fr = models.CharField("Nom (FR)", max_length=100, blank=True)
    first_name_ar = models.CharField("Prénom (AR)", max_length=100, blank=True)
    last_name_ar = models.CharField("Nom (AR)", max_length=100, blank=True)
    birth_date = models.DateField("Date de naissance", null=True, blank=True)
    gender = models.CharField(
        max_length=1, choices=Gender.choices, default=Gender.MALE
    )
    nationality = models.CharField(max_length=80, default="Marocaine")
    country = models.CharField(max_length=80, default="Maroc")
    cnie_expiry_date = models.DateField("Date d'expiration", null=True, blank=True)
    address_fr = models.TextField("Adresse postale (FR)", blank=True)
    address_ar = models.TextField("Adresse postale (AR)", blank=True)

    def __str__(self):
        return f"{self.first_name_fr} {self.last_name_fr} ({self.cnie_number})"


class CompanyProfile(models.Model):
    """Moroccan company profile aligned with inscription-entreprise.png."""

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="company_profile"
    )
    legal_form = models.CharField("Forme Juridique", max_length=60)
    ice_number = models.CharField("ICE (15 chiffres)", max_length=15)
    company_name = models.CharField("Raison Sociale", max_length=200)
    rc_number = models.CharField("N° Registre de Commerce", max_length=50)
    rc_city = models.CharField("Tribunal de Commerce / Ville RC", max_length=80)
    if_number = models.CharField("Identifiant Fiscal (IF)", max_length=30)
    cnss_number = models.CharField("N° affiliation CNSS", max_length=30, blank=True)
    sector = models.CharField("Secteur d'activité principal", max_length=150)

    address_line1 = models.CharField("Adresse du siège social", max_length=255)
    address_line2 = models.CharField("Complément d'adresse", max_length=255, blank=True)
    city = models.CharField("Ville", max_length=80)
    postal_code = models.CharField("Code Postal", max_length=20)
    landline_phone = models.CharField("Téléphone standard fixe", max_length=30)
    official_email = models.EmailField("Email officiel de l'entreprise")

    rep_full_name = models.CharField("Nom & Prénom du Représentant Légal", max_length=150)
    rep_cnie = models.CharField("N° CNIE Représentant", max_length=30, blank=True)
    rep_role = models.CharField("Qualité / Mandat Social", max_length=100)
    rep_mobile_otp = models.CharField("Téléphone Mobile Sécurisé (OTP)", max_length=30)

    def __str__(self):
        return f"{self.company_name} (ICE: {self.ice_number})"


class UserDocument(models.Model):
    """Identity, KYB, PV d'adjudication, and removal documents."""

    class DocType(models.TextChoices):
        CNIE = "CNIE", "CNIE / Passeport"
        RC = "RC", "Registre de Commerce"
        STATUTS = "STATUTS", "Statuts de l'entreprise"
        PV_ADJUDICATION = "PV_ADJUDICATION", "PV d'Adjudication"
        BON_SORTIE = "BON_SORTIE", "Bon de Sortie"
        OTHER = "OTHER", "Autre document"

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        VALIDATED = "VALIDATED", "Validé"
        REJECTED = "REJECTED", "Rejeté"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=150)
    doc_type = models.CharField(max_length=30, choices=DocType.choices, default=DocType.OTHER)
    file = models.FileField(upload_to="user_docs/")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.email}"
