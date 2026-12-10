from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CompanyProfile, IndividualProfile, User, UserDocument


class IndividualProfileInline(admin.StackedInline):
    model = IndividualProfile
    extra = 0


class CompanyProfileInline(admin.StackedInline):
    model = CompanyProfile
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "username", "account_type", "kyc_status", "eid_verified", "is_staff_admin", "is_staff")
    list_filter = ("account_type", "kyc_status", "eid_verified", "is_staff_admin")
    search_fields = ("email", "username", "first_name", "last_name", "phone_number")
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Domaine de l'État",
            {
                "fields": (
                    "account_type",
                    "phone_number",
                    "avatar",
                    "kyc_status",
                    "eid_verified",
                    "preferred_language",
                    "is_staff_admin",
                )
            },
        ),
    )
    inlines = [IndividualProfileInline, CompanyProfileInline]


@admin.register(UserDocument)
class UserDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "doc_type", "status", "uploaded_at")
    list_filter = ("doc_type", "status")
    search_fields = ("title", "user__email")
