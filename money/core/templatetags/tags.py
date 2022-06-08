import json
from django import template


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
