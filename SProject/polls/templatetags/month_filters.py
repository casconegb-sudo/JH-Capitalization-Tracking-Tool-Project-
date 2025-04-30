# Fuction that filters month for the history page
# Created by: Giovanni Cascone
# Created: April 2025

from datetime import datetime
from django import template

register = template.Library()

@register.filter
def format_month(value):
    """Format a date to 'Month YYYY'."""
    if isinstance(value, datetime):
        return value.strftime('%B %Y')
    return value

@register.simple_tag
def default_month():
    """Return the current month as YYYY-MM."""
    return datetime.today().strftime('%Y-%m')
