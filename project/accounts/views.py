from datetime import date
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from bids.models import Notification
from payments.models import PlatformSettings
from .forms import (
    AccountSettingsForm,
    CompanyRegistrationForm,
    EmailAuthenticationForm,
    IndividualRegistrationForm,
)
from .models import CompanyProfile, IndividualProfile, User


def login_view(request):
    if request.user.is_authenticated:
        return redirect("account_dashboard")

    next_url = request.GET.get("next") or request.POST.get("next") or ""
    form = EmailAuthenticationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.cleaned_data["user"]
        login(request, user)
        messages.success(request, f"Bienvenue, {user.get_display_name()}.")
        return redirect(next_url or ("admin_assets_list" if user.is_staff_admin else "account_dashboard"))

    return render(request, "accounts/login.html", {"form": form, "next_url": next_url})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect("home")


def register_choice_view(request):
    """Account type selection screen matching creation-compte.png."""
    if request.method == "POST":
        acc_type = request.POST.get("account_type", "particulier")
        if acc_type == "entreprise":
            return redirect("register_company")
        return redirect("register_individual")
    return render(request, "accounts/register_choice.html")


@transaction.atomic
def register_individual_view(request):
    """Individual registration screen matching inscription-particulier.png."""
    draft = request.session.get("individual_reg_draft", {})
    form = IndividualRegistrationForm(request.POST or None, initial=draft)
    if request.method == "POST":
        if request.POST.get("action") == "draft":
            request.session["individual_reg_draft"] = request.POST.dict()
            messages.info(request, "Brouillon d'inscription enregistré localement.")
            return redirect("register_individual")

        if form.is_valid():
            data = form.cleaned_data
            email = data["email"]
            username = email.split("@")[0][:25]
            if User.objects.filter(username=username).exists():
                username = f"{username}_{User.objects.count() + 1}"

            platform_cfg = PlatformSettings.get_solo()
            eid_ok = bool(data.get("eid_verified"))
            kyc = (
                User.KYCStatus.VERIFIED
                if (eid_ok and platform_cfg.auto_approve_individual_eid)
                else User.KYCStatus.PENDING
            )

            user = User.objects.create_user(
                username=username,
                email=email,
                password=data["password"],
                first_name=data["first_name_fr"],
                last_name=data["last_name_fr"],
                phone_number=data["phone_number"],
                account_type=User.AccountType.PARTICULIER,
                kyc_status=kyc,
                eid_verified=eid_ok,
            )
            IndividualProfile.objects.create(
                user=user,
                document_type=data.get("document_type") or "CNIE 2.0 (Biométrique)",
                cnie_number=data.get("cnie_number") or "AB 123489",
                first_name_fr=data["first_name_fr"],
                last_name_fr=data["last_name_fr"],
                first_name_ar=data.get("first_name_ar") or "",
                last_name_ar=data.get("last_name_ar") or "",
                birth_date=data.get("birth_date"),
                gender=data.get("gender") or "M",
                nationality=data.get("nationality") or "Marocaine",
                country=data.get("country") or "Maroc",
                cnie_expiry_date=data.get("cnie_expiry_date"),
                address_fr=data.get("address_fr") or "",
                address_ar=data.get("address_ar") or "",
            )
            Notification.objects.create(
                user=user,
                notif_type=Notification.NotifType.ACCOUNT_VERIFIED,
                title="Inscription validée",
                message="Bienvenue sur le portail des Domaines de l'État.",
            )
            request.session.pop("individual_reg_draft", None)
            login(request, user)
            messages.success(request, "Votre compte particulier a été créé avec succès !")
            return redirect("account_dashboard")

    return render(request, "accounts/register_individual.html", {"form": form})


@transaction.atomic
def register_company_view(request):
    """Company registration screen matching inscription-entreprise.png."""
    draft = request.session.get("company_reg_draft", {})
    form = CompanyRegistrationForm(request.POST or None, initial=draft)
    if request.method == "POST":
        if request.POST.get("action") == "draft":
            request.session["company_reg_draft"] = request.POST.dict()
            messages.info(request, "Brouillon entreprise enregistré localement.")
            return redirect("register_company")

        if form.is_valid():
            data = form.cleaned_data
            email = data["email"]
            username = email.split("@")[0][:25]
            if User.objects.filter(username=username).exists():
                username = f"{username}_{User.objects.count() + 1}"

            user = User.objects.create_user(
                username=username,
                email=email,
                password=data["password"],
                first_name=data["rep_full_name"].split(" ")[0],
                last_name=" ".join(data["rep_full_name"].split(" ")[1:]) or data["company_name"][:30],
                phone_number=data["rep_mobile_otp"],
                account_type=User.AccountType.ENTREPRISE,
                kyc_status=User.KYCStatus.PENDING,
                eid_verified=bool(data.get("eid_verified")),
            )
            CompanyProfile.objects.create(
                user=user,
                legal_form=data["legal_form"],
                ice_number=data["ice_number"],
                company_name=data["company_name"],
                rc_number=data["rc_number"],
                rc_city=data["rc_city"],
                if_number=data["if_number"],
                cnss_number=data.get("cnss_number") or "",
                sector=data["sector"],
                address_line1=data["address_line1"],
                address_line2=data.get("address_line2") or "",
                city=data["city"],
                postal_code=data["postal_code"],
                landline_phone=data["landline_phone"],
                official_email=data["official_email"],
                rep_full_name=data["rep_full_name"],
                rep_cnie=data.get("rep_cnie") or "AB 123489",
                rep_role=data["rep_role"],
                rep_mobile_otp=data["rep_mobile_otp"],
            )
            Notification.objects.create(
                user=user,
                notif_type=Notification.NotifType.ACCOUNT_VERIFIED,
                title="Dossier entreprise reçu",
                message=f"Votre dossier KYB pour {data['company_name']} est en cours de vérification.",
            )
            request.session.pop("company_reg_draft", None)
            login(request, user)
            messages.success(request, "Compte Entreprise créé ! Vous pouvez désormais consulter et enchérir.")
            return redirect("account_dashboard")

    return render(request, "accounts/register_company.html", {"form": form})


def eid_simulate_view(request):
    """Simulate Mon e-ID / DGSN certified citizen payload fetch."""
    return JsonResponse(
        {
            "verified": True,
            "document_type": "CNIE 2.0 (Biométrique)",
            "cnie_number": "AB •••• 89",
            "cnie_raw": "AB 123489",
            "first_name_fr": "Mehdi",
            "last_name_fr": "BENJELLOUN",
            "first_name_ar": "المهدي",
            "last_name_ar": "بن جلون",
            "birth_date": "1988-08-14",
            "gender": "M",
            "nationality": "Marocaine",
            "country": "Maroc",
            "cnie_expiry_date": "2032-05-28",
            "address_fr": "14, Avenue Mohammed VI, Souissi, Rabat",
            "address_ar": "14، شارع محمد السادس، السويسي، الرباط",
            "rep_full_name": "BESALEM Ahmad",
        }
    )


@login_required
def profile_settings_view(request):
    """Profile & security settings inside the compte.png sidebar shell (/compte/informations/)."""
    user = request.user
    profile_form = AccountSettingsForm(request.POST or None, request.FILES or None, instance=user)
    pw_form = PasswordChangeForm(user, request.POST or None)

    if request.method == "POST":
        form_type = request.POST.get("form_type", "profile")
        if form_type == "profile" and profile_form.is_valid():
            u = profile_form.save()
            request.session["ui_lang"] = u.preferred_language
            if hasattr(u, "individual_profile"):
                ind = u.individual_profile
                ind.first_name_fr = request.POST.get("ind_first_name_fr", ind.first_name_fr)
                ind.last_name_fr = request.POST.get("ind_last_name_fr", ind.last_name_fr)
                ind.address_fr = request.POST.get("ind_address_fr", ind.address_fr)
                ind.save()
            elif hasattr(u, "company_profile"):
                comp = u.company_profile
                comp.company_name = request.POST.get("comp_name", comp.company_name)
                comp.address_line1 = request.POST.get("comp_address", comp.address_line1)
                comp.city = request.POST.get("comp_city", comp.city)
                comp.save()
            messages.success(request, "Vos informations ont été mises à jour.")
            return redirect("account_profile")

        elif form_type == "password" and pw_form.is_valid():
            u = pw_form.save()
            update_session_auth_hash(request, u)
            messages.success(request, "Votre mot de passe a été modifié avec succès.")
            return redirect("account_profile")

    return render(
        request,
        "accounts/profile_settings.html",
        {
            "profile_form": profile_form,
            "pw_form": pw_form,
            "dash_nav": "profile",
        },
    )
