from django.urls import path
from core.urls import get_urlpatterns

from .views import StockClassView, StockPriceClassView, StockTransactionClassView, WalletClassView, WalletTransactionClassView, load_stock_prices

urlpatterns = get_urlpatterns([
    StockClassView,
    StockPriceClassView,
    StockTransactionClassView,
    WalletClassView,
    WalletTransactionClassView,
])

urlpatterns += [
    path('update_prices', load_stock_prices, name='update_prices'),
]
