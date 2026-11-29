from django.conf import settings


def fontawesome(request):
    return {'FONTAWESOME_KIT_URL': settings.FONTAWESOME_KIT_URL}
