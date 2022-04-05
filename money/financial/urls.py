from core.urls import get_urlpatterns

from .views import AccountClassView, ChartOfAccountClassView, ChartOfAccountDetailClassView, TransactionClassView

urlpatterns = get_urlpatterns([
    AccountClassView,
    ChartOfAccountClassView,
    ChartOfAccountDetailClassView,
    TransactionClassView
])
