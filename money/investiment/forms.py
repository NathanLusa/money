from core.forms import BaseModelForm, BaseViewForm
from core.fields import DateField

from localflavor.br.forms import BRCNPJField

from .models import Stock, StockPrice, StockDividends, StockInfo, StockDocument, Wallet, WalletStock, WalletProjection, WalletTransaction


class StockForm(BaseModelForm):
    cnpj = BRCNPJField(min_length=16)

    class Meta:
        model = Stock
        fields = ['name', 'symbol', 'cnpj', 'type', ]


class StockViewForm(BaseViewForm, StockForm):
    form_class = StockForm


class StockPriceForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = StockPrice
        fields = ['stock', 'price', 'date']


class StockDividendsForm(BaseModelForm):
    class Meta:
        model = StockDividends
        fields = ['stock', 'ex_date', 'pay_date',
                  'value', 'effective_value', 'type']


class StockInfoForm(BaseModelForm):
    class Meta:
        model = StockInfo
        fields = ['stock', 'market_cap', ]


class StockDocumentForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = StockDocument
        fields = ['date', 'description', 'url']


class WalletForm(BaseModelForm):
    class Meta:
        model = Wallet
        fields = ['name', ]


class WalletViewForm(BaseViewForm, WalletForm):
    form_class = WalletForm


class WalletProjectionForm(BaseModelForm):
    class Meta:
        model = WalletProjection
        fields = ['wallet', 'stock_type', 'percent', ]


class WalletStockForm(BaseModelForm):
    class Meta:
        model = WalletStock
        fields = ['wallet', 'stock', 'percent_projection', ]


class WalletTransactionForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = WalletTransaction
        fields = ['wallet_stock', 'account', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes']
