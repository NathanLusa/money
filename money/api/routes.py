# from rest_framework import routers
from rest_framework_nested import routers

from investiment.api import StockViewSet, StockPriceViewSet, StockTransactionViewSet
from financial.api import AccountViewSet, TransactionViewSet, TransferViewSet, ChartOfAccountViewSet, ChartOfAccountDetailViewSet

router = routers.DefaultRouter()
# router = routers.SimpleRouter()


# Investment
router.register(r'stocks', StockViewSet)

# stocks_router = routers.NestedSimpleRouter(router, r'stocks', lookup='stock')
stocks_router = routers.NestedDefaultRouter(
    router, r'stocks', lookup='stock')
stocks_router.register(r'prices', StockPriceViewSet, basename='stock-price')
stocks_router.register(
    r'transactions', StockTransactionViewSet, basename='stock-transaction')

# router.register(r'stocks/prices', StockPriceViewSet)
# router.register(r'stocks/transactions', StockTransactionViewSet)

# Financial
# router.register(r'chartofaccounts', ChartOfAccountViewSet)
# router.register(r'chartofaccounts/details', ChartOfAccountDetailViewSet)
router.register(r'accounts', AccountViewSet)
# router.register(r'transactions', TransactionViewSet)
# router.register(r'tranfers', TransferViewSet)
