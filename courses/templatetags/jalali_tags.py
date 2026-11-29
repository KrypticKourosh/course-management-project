import datetime

import jdatetime
from django import template

register = template.Library()


@register.filter
def jalali(value):
    """Convert a Gregorian date or datetime to a formatted Jalali date string."""
    if not value:
        return ''
    if isinstance(value, datetime.datetime):
        value = value.date()
    if isinstance(value, datetime.date):
        return jdatetime.date.fromgregorian(date=value).strftime('%Y/%m/%d')
    return value
