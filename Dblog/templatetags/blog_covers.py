from django import template

from Dblog.editorial import editorial_cover

register = template.Library()
register.simple_tag(editorial_cover)
