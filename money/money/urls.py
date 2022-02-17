"""money URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core import views
from api import router, stocks_router, accounts_router, chart_of_accounts_router


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.index, name='index'),

    path('api/', include(router.urls)),
    path('api/', include(stocks_router.urls)),
    path('api/', include(accounts_router.urls)),
    path('api/', include(chart_of_accounts_router.urls)),
    path('api-auth/', include('rest_framework.urls')),

    path('', include('financial.urls')),
    # path('accounts/', include('financial.urls.accounts')),
    # path('chart-of-accounts/', include('financial.urls.chart_of_accounts')),
    # path('chart-of-accounts-detail/', include('financial.urls.chart_of_accounts_detail')),
    # path('transactions/', include('financial.urls.transactions')),

] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
