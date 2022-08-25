from django.urls import path

from core.urls import get_urlpatterns

from .views import AccountClassView, ChartOfAccountClassView, ChartOfAccountDetailClassView, TransactionClassView, TransferClassView, account_formset

urlpatterns = get_urlpatterns([
    AccountClassView,
    ChartOfAccountClassView,
    ChartOfAccountDetailClassView,
    TransactionClassView,
    TransferClassView,
])

urlpatterns += [
    path('account_formset', account_formset, name='account_formset'),
]
