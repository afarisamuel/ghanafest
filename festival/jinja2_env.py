from decimal import Decimal
from django.templatetags.static import static
from django.urls import reverse
from jinja2 import Environment


def format_currency(value):
    """Format a numeric or Decimal value as CAD currency."""
    try:
        amount = Decimal(str(value))
    except Exception:
        return f"CAD ${value}"
    if amount == amount.to_integral_value():
        return f"CAD ${int(amount):,}"
    return f"CAD ${amount:,.2f}"


def url_for(viewname, *args, **kwargs):
    """Jinja2-friendly wrapper around django.urls.reverse."""
    return reverse(viewname, args=args or None, kwargs=kwargs or None)


def environment(**options):
    """Create and configure the Jinja2 template environment for Django."""
    env = Environment(**options)
    env.globals.update({
        'static': static,
        'url': url_for,
    })
    env.filters['currency'] = format_currency
    return env
