from django.db.utils import OperationalError, ProgrammingError


def global_ui_context(request):
    """Provide shared navigation categories, language mode, and unread notifications."""
    lang = request.session.get("ui_lang", "fr")
    if request.user.is_authenticated and getattr(request.user, "preferred_language", None):
        lang = request.session.get("ui_lang", request.user.preferred_language)

    nav_categories = []
    unread_notifications = []
    unread_count = 0

    try:
        from auctions.models import Category

        nav_categories = list(Category.objects.order_by("display_order", "name")[:8])
        if request.user.is_authenticated:
            from bids.models import Notification

            qs = Notification.objects.filter(user=request.user).order_by("-created_at")
            unread_count = qs.filter(is_read=False).count()
            unread_notifications = list(qs[:6])
    except (OperationalError, ProgrammingError):
        # Database tables may not exist yet before initial migrations
        pass

    return {
        "ui_lang": lang,
        "is_rtl": lang == "ar",
        "nav_categories": nav_categories,
        "unread_notifications": unread_notifications,
        "unread_notifications_count": unread_count,
    }
