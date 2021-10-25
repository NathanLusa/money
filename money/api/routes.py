from rest_framework import routers

from investiment.api import StockViewSet, StockPriceViewSet, StockTransactionViewSet
from financial.api import AccountViewSet, TransactionViewSet, TransferViewSet, ChartOfAccountViewSet, ChartOfAccountDetailViewSet

router = routers.DefaultRouter()

# Investment
router.register(r'stocks', StockViewSet)
router.register(r'stocks/prices', StockPriceViewSet)
router.register(r'stocks/transactions', StockTransactionViewSet)

# Financial
router.register(r'chartofaccounts', ChartOfAccountViewSet)
router.register(r'chartofaccounts/details', ChartOfAccountDetailViewSet)
router.register(r'accounts', AccountViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'tranfers', TransferViewSet)
