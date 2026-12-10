from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import CompanyProfile, IndividualProfile, User


class EmailAuthenticationForm(forms.Form):
    email = forms.EmailField(label="Adresse e-mail")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get("email")
        password = cleaned.get("password")
        if email and password:
            user = authenticate(email=email, password=password)
            if user is None:
                # Also allow username fallback if someone logs in with username
                try:
                    u = User.objects.get(username=email)
                    user = authenticate(email=u.email, password=password)
                except User.DoesNotExist:
                    user = None
            if user is None:
                raise forms.ValidationError("Identifiants incorrects. Vérifiez votre email et votre mot de passe.")
            if not user.is_active:
                raise forms.ValidationError("Ce compte est désactivé.")
            cleaned["user"] = user
        return cleaned


class IndividualRegistrationForm(forms.Form):
    # e-ID / CNIE fields
    document_type = forms.CharField(initial="CNIE 2.0 (Biométrique)", required=False)
    cnie_number = forms.CharField(max_length=30, required=False)
    first_name_fr = forms.CharField(max_length=100)
    last_name_fr = forms.CharField(max_length=100)
    first_name_ar = forms.CharField(max_length=100, required=False)
    last_name_ar = forms.CharField(max_length=100, required=False)
    birth_date = forms.DateField(required=False)
    gender = forms.ChoiceField(choices=IndividualProfile.Gender.choices, initial="M", required=False)
    nationality = forms.CharField(max_length=80, initial="Marocaine", required=False)
    country = forms.CharField(max_length=80, initial="Maroc", required=False)
    cnie_expiry_date = forms.DateField(required=False)
    address_fr = forms.CharField(required=False)
    address_ar = forms.CharField(required=False)
    eid_verified = forms.BooleanField(required=False)

    # Credentials
    email = forms.EmailField()
    phone_number = forms.CharField(max_length=30)
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)
    accept_accuracy = forms.BooleanField()
    accept_terms = forms.BooleanField()

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cette adresse e-mail.")
        return email

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get("password")
        pw2 = cleaned.get("password_confirm")
        if pw and pw2 and pw != pw2:
            self.add_error("password_confirm", "Les deux mots de passe ne correspondent pas.")
        if pw:
            validate_password(pw)
        return cleaned


class CompanyRegistrationForm(forms.Form):
    # Company info
    legal_form = forms.CharField(max_length=60)
    ice_number = forms.CharField(max_length=15, min_length=15)
    company_name = forms.CharField(max_length=200)
    rc_number = forms.CharField(max_length=50)
    rc_city = forms.CharField(max_length=80)
    if_number = forms.CharField(max_length=30)
    cnss_number = forms.CharField(max_length=30, required=False)
    sector = forms.CharField(max_length=150)

    # HQ Address
    address_line1 = forms.CharField(max_length=255)
    address_line2 = forms.CharField(max_length=255, required=False)
    city = forms.CharField(max_length=80)
    postal_code = forms.CharField(max_length=20)
    landline_phone = forms.CharField(max_length=30)
    official_email = forms.EmailField()

    # Admin Credentials
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)

    # Legal Representative
    rep_full_name = forms.CharField(max_length=150)
    rep_cnie = forms.CharField(max_length=30, required=False)
    rep_role = forms.CharField(max_length=100)
    rep_mobile_otp = forms.CharField(max_length=30)
    eid_verified = forms.BooleanField(required=False)

    accept_accuracy = forms.BooleanField()
    accept_terms = forms.BooleanField()

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Un compte existe déjà avec cet e-mail administrateur.")
        return email

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get("password")
        pw2 = cleaned.get("password_confirm")
        if pw and pw2 and pw != pw2:
            self.add_error("password_confirm", "Les mots de passe ne correspondent pas.")
        if pw:
            validate_password(pw)
        return cleaned


class AccountSettingsForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone_number", "preferred_language", "avatar")
