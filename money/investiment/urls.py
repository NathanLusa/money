from core.urls import get_urlpatterns

from .views import StockClassView, StockPriceClassView, StockTransactionClassView

urlpatterns = get_urlpatterns([
    StockClassView,
    StockPriceClassView,
    StockTransactionClassView,
])
