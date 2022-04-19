from django.urls import reverse_lazy
from django.shortcuts import render

from .facade import get_stocks_positions
from .forms import StockForm, StockPriceForm, StockTransactionForm
from .models import Stock, StockPrice, StockTransaction
from core.views import CrudListView, CrudCreateView, CrudUpdateView, CrudDeleteView, CrudClassView


def dashboard(request):
    # stock_transactions = StockTransaction.objects.all().select_related('stock')
    stocks_positions = get_stocks_positions()
    # accounts = Account.objects.all()

    # return render(request, "index.html", context={'transactions': stock_transactions})
    return render(request, "dashboard.html", context={
        'transactions': stocks_positions,
        # 'accounts': accounts,
    })


class StockClassView(CrudClassView):
    model = Stock
    form_class = StockForm
    success_url = reverse_lazy('stock-list')

    list_class_view_name = 'StockListView'
    create_class_view_name = 'StockCreateView'
    update_class_view_name = 'StockUpdateView'
    delete_class_view_name = 'StockDeleteView'


class StockListView(CrudListView):
    model = Stock
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'name', 'label': 'Name'},
        {'field': 'symbol', 'label': 'Symbol'},
        {'field': 'account', 'label': 'Account'},
    ]
    class_view = StockClassView


class StockCreateView(CrudCreateView):
    model = Stock
    form_class = StockForm
    class_view = StockClassView


class StockUpdateView(CrudUpdateView):
    model = Stock
    form_class = StockForm
    class_view = StockClassView


class StockDeleteView(CrudDeleteView):
    model = Stock
    class_view = StockClassView


class StockPriceClassView(CrudClassView):
    model = StockPrice
    form_class = StockPriceForm
    success_url = reverse_lazy('stockprice-list')

    list_class_view_name = 'StockPriceListView'
    create_class_view_name = 'StockPriceCreateView'
    update_class_view_name = 'StockPriceUpdateView'
    delete_class_view_name = 'StockPriceDeleteView'


class StockPriceListView(CrudListView):
    model = StockPrice
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'price', 'label': 'Price'},
        {'field': 'date', 'label': 'Date'},
    ]
    class_view = StockPriceClassView

    def get_ordering(self):
        return ['stock', 'date']


class StockPriceCreateView(CrudCreateView):
    model = StockPrice
    form_class = StockPriceForm
    class_view = StockPriceClassView


class StockPriceUpdateView(CrudUpdateView):
    model = StockPrice
    form_class = StockPriceForm
    class_view = StockPriceClassView


class StockPriceDeleteView(CrudDeleteView):
    model = StockPrice
    class_view = StockPriceClassView


class StockTransactionClassView(CrudClassView):
    model = StockTransaction
    form_class = StockTransactionForm
    success_url = reverse_lazy('stocktransaction-list')

    list_class_view_name = 'StockTransactionListView'
    create_class_view_name = 'StockTransactionCreateView'
    update_class_view_name = 'StockTransactionUpdateView'
    delete_class_view_name = 'StockTransactionDeleteView'


class StockTransactionListView(CrudListView):
    model = StockTransaction
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'transaction_type', 'label': 'Type'},
        {'field': 'price', 'label': 'Price'},
        {'field': 'quantity', 'label': 'Quantity'},
        {'field': 'date', 'label': 'Date'},
        {'field': 'taxes', 'label': 'Taxes'},
    ]
    class_view = StockTransactionClassView


class StockTransactionCreateView(CrudCreateView):
    model = StockTransaction
    form_class = StockTransactionForm
    class_view = StockTransactionClassView


class StockTransactionUpdateView(CrudUpdateView):
    model = StockTransaction
    form_class = StockTransactionForm
    class_view = StockTransactionClassView


class StockTransactionDeleteView(CrudDeleteView):
    model = StockTransaction
    class_view = StockTransactionClassView
