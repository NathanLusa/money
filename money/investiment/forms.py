from core.forms import BaseModelForm
from core.fields import DateField

from localflavor.br.forms import BRCNPJField

from .models import Stock, StockPrice, Wallet, WalletTransaction


class StockForm(BaseModelForm):
    cnpj = BRCNPJField(min_length=16)

    class Meta:
        model = Stock
        fields = ['name', 'symbol', 'cnpj', 'type', 'market_cap', ]


class StockPriceForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = StockPrice
        fields = ['stock', 'price', 'date']


class WalletForm(BaseModelForm):
    class Meta:
        model = Wallet
        fields = ['name', ]


class WalletTransactionForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = WalletTransaction
        fields = ['wallet', 'stock', 'account', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes']
