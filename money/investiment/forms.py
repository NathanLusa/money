from core.forms import BaseModelForm
from core.fields import DateField

from .models import Stock, StockPrice, StockTransaction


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
