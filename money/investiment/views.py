from datetime import date, timedelta
from django.urls import reverse_lazy
from django.shortcuts import redirect, render
from django.db.models import F, Max, Min
from django.db.models.functions import Coalesce

from .facade import get_stocks_positions, get_wallet_stocks_positions
from .forms import StockForm, StockPriceForm, StockTransactionForm, WalletForm, WalletTransactionForm
from .models import Stock, StockPrice, StockTransaction, Wallet, WalletTransaction
from core.views import CrudListView, CrudCreateView, CrudUpdateView, CrudDeleteView, CrudClassView, CrudViewView
from stock_price import get_stock_price


def dashboard(request):
    date_filter = request.GET['date'] if 'date' in request.GET else date.today(
    ).strftime('%Y-%m-%d')
    stocks = get_stocks_positions(date_filter)
    wallet_stocks = get_wallet_stocks_positions('Main')

    return render(request, "dashboard.html", context={
        'stocks': stocks,
        'wallet_stocks': wallet_stocks,
        'date_filter': date_filter,
    })


def load_stock_prices(request):
    stocks = Stock.objects.annotate(
        first_price=Min('prices__date'),
        first_transaction=Min('transactions__date'),
    ).filter(
        first_transaction__lt=F('first_price')
    ).order_by('symbol')

    for stock in stocks:
        start_date = stock.first_transaction
        end_date = stock.first_price

        prices = get_stock_price(stock.symbol, start_date, end_date)
        for price in prices:
            StockPrice.objects.create(
                stock=stock, date=price['date'], price=price['price'])

    current_date = date.today()
    stocks = Stock.objects.annotate(
        last_price=Coalesce(
            Max('prices__date'),
            Min('transactions__date')
        ),
    ).filter(
        last_price__lt=current_date - timedelta(days=1)
    ).order_by('symbol')

    for stock in stocks:
        prices = get_stock_price(
            stock.symbol, stock.last_price + timedelta(days=1), current_date)
        for price in prices:
            StockPrice.objects.create(
                stock=stock, date=price['date'], price=price['price'])

    return redirect(reverse_lazy('index'))


class StockClassView(CrudClassView):
    model = Stock
    form_class = StockForm
    success_url = reverse_lazy('stock-list')

    list_class_view_name = 'StockListView'
    view_class_view_name = 'StockViewView'
    create_class_view_name = 'StockCreateView'
    update_class_view_name = 'StockUpdateView'
    delete_class_view_name = 'StockDeleteView'


class StockListView(CrudListView):
    model = Stock
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'name', 'label': 'Name'},
        {'field': 'symbol', 'label': 'Symbol'},
        {'field': 'type', 'label': 'Type'},
        {'field': 'account', 'label': 'Account'},
    ]
    class_view = StockClassView


class StockViewView(CrudViewView):
    model = Stock
    form_class = StockForm
    class_view = StockClassView
    context_object_name = 'stock'
    template_name = 'stock/view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transactions'] = StockTransaction.objects.filter(
            stock=context['object']).order_by('date')
        return context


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


class WalletClassView(CrudClassView):
    model = Wallet
    form_class = WalletForm
    success_url = reverse_lazy('wallet-list')

    list_class_view_name = 'WalletListView'
    create_class_view_name = 'WalletCreateView'
    update_class_view_name = 'WalletUpdateView'
    delete_class_view_name = 'WalletDeleteView'


class WalletListView(CrudListView):
    model = Wallet
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'name', 'label': 'Name'},
        # {'field': 'symbol', 'label': 'Symbol'},
        # {'field': 'account', 'label': 'Account'},
    ]
    class_view = WalletClassView


class WalletCreateView(CrudCreateView):
    model = Wallet
    form_class = WalletForm
    class_view = WalletClassView


class WalletUpdateView(CrudUpdateView):
    model = Wallet
    form_class = WalletForm
    class_view = WalletClassView


class WalletDeleteView(CrudDeleteView):
    model = Wallet
    class_view = WalletClassView


class WalletTransactionClassView(CrudClassView):
    model = WalletTransaction
    form_class = WalletTransactionForm
    success_url = reverse_lazy('wallettransaction-list')

    list_class_view_name = 'WalletTransactionListView'
    create_class_view_name = 'WalletTransactionCreateView'
    update_class_view_name = 'WalletTransactionUpdateView'
    delete_class_view_name = 'WalletTransactionDeleteView'


class WalletTransactionListView(CrudListView):
    model = WalletTransaction
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'wallet', 'label': 'Wallet'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'transaction_type', 'label': 'Type'},
        {'field': 'price', 'label': 'Price'},
        {'field': 'quantity', 'label': 'Quantity'},
        {'field': 'date', 'label': 'Date'},
        {'field': 'taxes', 'label': 'Taxes'},
    ]
    class_view = WalletTransactionClassView


class WalletTransactionCreateView(CrudCreateView):
    model = WalletTransaction
    form_class = WalletTransactionForm
    class_view = WalletTransactionClassView


class WalletTransactionUpdateView(CrudUpdateView):
    model = WalletTransaction
    form_class = WalletTransactionForm
    class_view = WalletTransactionClassView


class WalletTransactionDeleteView(CrudDeleteView):
    model = WalletTransaction
    class_view = WalletTransactionClassView
