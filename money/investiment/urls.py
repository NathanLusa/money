from django.urls import path
from core.urls import get_urlpatterns

from .views import StockClassView, StockPriceClassView, StockDividendsClassView, WalletClassView, WalletTransactionClassView, load_stock_prices, load_stock_info

urlpatterns = get_urlpatterns([
    StockClassView,
    StockPriceClassView,
    StockDividendsClassView,
    WalletClassView,
    WalletTransactionClassView,
])

urlpatterns += [
    path('update_prices', load_stock_prices, name='update_prices'),
    path('update_info', load_stock_info, name='update_info'),
]
