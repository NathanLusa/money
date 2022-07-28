from rest_framework_nested import routers

from investiment.api import StockViewSet, StockPriceViewSet, StockDividendsViewSet, StockInfoViewSet, StockDocumentViewSet, WalletViewSet, WalletStockViewSet, WalletTransactionViewSet
from financial.api import AccountViewSet, TransactionViewSet, TransferViewSet, ChartOfAccountViewSet, ChartOfAccountDetailViewSet

router = routers.DefaultRouter()


# Investment
router.register(r'stocks', StockViewSet)

stocks_router = routers.NestedSimpleRouter(router, r'stocks', lookup='stock')
stocks_router.register(r'prices', StockPriceViewSet, basename='stock-price')
stocks_router.register(r'dividends', StockDividendsViewSet,
                       basename='stock-dividends')
stocks_router.register(r'info', StockInfoViewSet, basename='stock-info')
stocks_router.register(r'document', StockDocumentViewSet,
                       basename='stock-document')

# Investment - Wallet
router.register(r'wallets', WalletViewSet)
wallets_router = routers.NestedSimpleRouter(
    router, r'wallets', lookup='wallet')
wallets_router.register(r'stocks', WalletStockViewSet, basename='wallet-stock')
wallets_router.register(
    r'transactions', WalletTransactionViewSet, basename='wallet-transaction')


# Financial
router.register(r'chartofaccounts', ChartOfAccountViewSet)
chart_of_accounts_router = routers.NestedSimpleRouter(
    router, r'chartofaccounts', lookup='chartofaccount')
chart_of_accounts_router.register(
    r'chartofaccounts/details', ChartOfAccountDetailViewSet, basename='chartofaccount-detail')

router.register(r'accounts', AccountViewSet)
accounts_router = routers.NestedSimpleRouter(
    router, r'accounts', lookup='account')
accounts_router.register(
    r'transactions', TransactionViewSet, basename='account-transaction')
accounts_router.register(r'transfers', TransferViewSet,
                         basename='account-transfer')
