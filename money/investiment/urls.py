from django.urls import path
from core.urls import get_urlpatterns

from .views import StockClassView, StockPriceClassView, StockDividendsClassView, StockInfoClassView, StockDocumentClassView, \
    WalletClassView, WalletProjectionClassView, WalletStockClassView, WalletTransactionClassView, WalletDividendClassView, \
    load_stock_prices, load_stock_info, recalc_pm, load_yields, launch_dividends, load_documents, decision_view

urlpatterns = get_urlpatterns([
    StockClassView,
    StockPriceClassView,
    StockDividendsClassView,
    StockInfoClassView,
    StockDocumentClassView,
    WalletClassView,
    WalletProjectionClassView,
    WalletStockClassView,
    WalletTransactionClassView,
    WalletDividendClassView,
])

urlpatterns += [
    path('update_prices', load_stock_prices, name='update_prices'),
    path('update_info', load_stock_info, name='update_info'),
    path('recalc_pm', recalc_pm, name='recalc_pm'),
    path('update_yield', load_yields, name='update_yield'),
    path('launch_dividends', launch_dividends, name='launch_dividends'),
    path('load_documents', load_documents, name='load_documents'),
    path('decision_view', decision_view, name='decision_view'),
]
