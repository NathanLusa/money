import json
from decimal import Decimal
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
def get_field(instance, field_name, default=''):
    fields = field_name.split('.')
    if len(fields) > 1:
        instance = get_field(instance, fields[0])
        return get_field(instance, '.'.join(fields[1:]))
    return getattr(instance, field_name) or default


@register.filter('get_dict')
def get_dict(param):
    return json.loads(param.replace("'", "\""))


@register.filter('format')
def format(value, arg):
    match arg:
        case FormatType.CURRENCY | FormatType.CURRENCY.value:
            return "R$ {:,.2f}".format(value if value else 0)
        case FormatType.DATE | FormatType.DATE.value:
            return value.strftime('%d/%m/%Y')
        case FormatType.DATETIME | FormatType.DATETIME.value:
            return value.strftime('%d/%m/%Y %H:%M:%S')
        case FormatType.DECIMAL | FormatType.DECIMAL.value:
            return "R$ {:,.2f}".format(value if value else 0)
        case FormatType.TIME | FormatType.TIME.value:
            return value.strftime('%H:%M:%S')
        case FormatType.INTEGER | FormatType.INTEGER.value:
            return value if value else 0
        case FormatType.PERCENT | FormatType.PERCENT.value:
            return "{:,.2f} %".format(value if value else 0)

    return value


@register.filter('is_format_link')
def is_format_link(arg):
    return (arg == FormatType.LINK) or (arg == FormatType.LINK.value)


@register.filter('sum_field_list')
def sum_field_list(list, field):
    return sum([Decimal(get_field(item, field, '0.00')) for item in list])
