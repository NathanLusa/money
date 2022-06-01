from django.urls import path
from core.urls import get_urlpatterns

from .views import StockClassView, StockPriceClassView, StockDividendsClassView, WalletClassView, WalletTransactionClassView, load_stock_prices

urlpatterns = get_urlpatterns([
    StockClassView,
    StockPriceClassView,
    StockDividendsClassView,
    WalletClassView,
    WalletTransactionClassView,
])

urlpatterns += [
    path('update_prices', load_stock_prices, name='update_prices'),
]
