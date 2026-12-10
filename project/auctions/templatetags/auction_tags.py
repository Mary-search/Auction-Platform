from decimal import Decimal
from django import template

register = template.Library()


@register.filter
def format_mad(value):
    """Format numeric value with space thousands separator (e.g. 450 000)."""
    if value is None or value == "":
        return "0"
    try:
        num = int(round(Decimal(str(value))))
        return f"{num:,}".replace(",", " ")
    except Exception:
        return str(value)


@register.filter
def format_mad_compact(value):
    """Compact format for small home cards (e.g. 100k, 42k, 65k)."""
    if value is None or value == "":
        return "0"
    try:
        num = int(round(Decimal(str(value))))
        if num >= 1000 and num % 1000 == 0 and num < 1000000:
            return f"{num // 1000}k"
        return f"{num:,}".replace(",", " ")
    except Exception:
        return str(value)


@register.filter
def get_item(mapping, key):
    if isinstance(mapping, dict):
        return mapping.get(key)
    return None
