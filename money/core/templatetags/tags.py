import json
from django import template

from core.enums import FormatType


register = template.Library()

# @register.filter('startswith')
# def startswith(text, starts):
#     if isinstance(text, str):
#         return text.startswith(starts)
#     return False


# @register.filter('lpadzero')
# def lpadzero(value, arg):
#     return format(value, arg)

@register.filter('get_field')
def get_field(instance, field_name):
    return getattr(instance, field_name) or ''


@register.filter('get_dict')
def get_dict(param):
    return json.loads(param.replace("'", "\""))


@register.filter('format')
def format(value, arg):
    match arg:
        case FormatType.CURRENCY:
            return "R$ {:,.2f}".format(value if value else 0)
        case FormatType.DATE:
            return value.strftime('%d/%m/%Y')
        case FormatType.DATETIME:
            return value.strftime('%d/%m/%Y %H:%M:%S')
        case FormatType.DECIMAL:
            return "R$ {:,.2f}".format(value if value else 0)
        case FormatType.TIME:
            return value.strftime('%H:%M:%S')

    return value
