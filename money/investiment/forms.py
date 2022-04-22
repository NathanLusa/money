from core.forms import BaseModelForm
from core.fields import DateField

from .models import Stock, StockPrice, StockTransaction, Wallet, WalletTransaction


class StockForm(BaseModelForm):
    class Meta:
        model = Stock
        fields = ['account', 'name', 'symbol']


class StockPriceForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = StockPrice
        fields = ['stock', 'price', 'date']


class StockTransactionForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = StockTransaction
        fields = ['stock', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes']


class WalletForm(BaseModelForm):
    class Meta:
        model = Wallet
        fields = ['name', ]


class WalletTransactionForm(BaseModelForm):
    date = DateField()

    class Meta:
        model = WalletTransaction
        fields = ['wallet', 'stock', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes']
