from django import template
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

register = template.Library()


# produces mono-spaced, bordered badge
@register.filter(needs_autoescape=True)
def badge_code(text, autoescape=True):
    escaped = conditional_escape(text) if autoescape else text
    return mark_safe(f'<span class="badge text-bg-light border font-monospace">{escaped}</span>')
