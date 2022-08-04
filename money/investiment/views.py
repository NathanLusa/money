from datetime import date, timedelta
from django.urls import reverse_lazy
from django.shortcuts import redirect, render
from django.db.models import F, Max, Min, Prefetch, Q, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce

from .functions import recalc_pm as recalc_stock_pm, launch_dividends_transactions
from .facade import get_wallet_stocks_positions
from .forms import StockForm, StockViewForm, StockPriceForm, StockDividendsForm, StockInfoForm, StockDocumentForm, WalletForm, WalletViewForm, WalletStockForm, WalletProjectionForm, WalletTransactionForm
from .models import Stock, StockPrice, StockDividends, StockInfo, StockDocument, Wallet, WalletStock, WalletProjection, WalletTransaction, WalletDividend
from core.enums import FormatType
from core.views import CrudListView, CrudCreateView, CrudUpdateView, CrudDeleteView, CrudClassView, CrudViewView
from stock_price import get_stock_price
from stock_info import get_info
from stock_yield import get_yield_list
from stock_document import get_document_list


def dashboard(request):
    wallet_list = Wallet.objects.all()

    only_opened_positions_filter = request.GET[
        'only_opened_positions'] if 'only_opened_positions' in request.GET else False
    stock_type_filter = request.GET['stock_type'] if 'stock_type' in request.GET else ''
    date_filter = request.GET['date'] if 'date' in request.GET else date.today(
    ).strftime('%Y-%m-%d')
    wallet_filter = request.GET['wallet'] if 'wallet' in request.GET else (
        wallet_list.first().id if wallet_list else 0)

    wallet_stocks = get_wallet_stocks_positions(
        wallet_filter, date_filter, stock_type_filter, only_opened_positions_filter)

    filters = {
        'date': date_filter,
        'wallet': int(wallet_filter),
        'stock_type': stock_type_filter,
        'only_opened_positions': only_opened_positions_filter,
    }

    return render(request, "dashboard.html", context={
        'wallet_list': wallet_list,
        'wallet_stocks': wallet_stocks,
        'stock_type_list': (x[1] for x in Stock.STOCK_TYPE),
        'filters': filters,
    })


def load_stock_prices(request):
    stocks = Stock.objects.annotate(
        first_price=Min('prices__date'),
        first_transaction=Min('wallets__transactions__date'),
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
            Min('wallets__transactions__date')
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


def load_stock_info(requests):
    stocks = Stock.objects.all()

    for stock in stocks:
        info = get_info(stock.symbol, stock.type)
        if not stock.has_info:
            stock_info = StockInfo.objects.create(
                stock=stock, market_cap=info['market_cap'])
            stock.info = stock_info

        stock.info.market_cap = info['market_cap']
        stock.info.save()
        print(stock.type, stock.symbol, info['market_cap'])

    return redirect(reverse_lazy('index'))


def recalc_pm(request):
    wallet = request.GET['wallet'] if 'wallet' in request.GET else 0
    account = request.GET['account'] if 'account' in request.GET else 0
    stock = request.GET['stock'] if 'stock' in request.GET else 0

    if stock == 0:
        stocks = WalletStock.objects.filter(wallet_id=wallet)
        for stock in stocks:
            recalc_stock_pm(wallet, account, stock.id)
    else:
        recalc_stock_pm(wallet, account, stock)

    response = redirect(reverse_lazy('index'))
    response['Location'] += '?wallet=' + wallet
    return response


def load_yields(request):
    stocks = Stock.objects.all()
    for stock in stocks:
        yield_list = get_yield_list(stock.symbol, stock.type)
        for yield_obj in yield_list:
            dividend = stock.dividends.filter(
                pay_date=yield_obj['pay_date'],
                ex_date=yield_obj['ex_date'],
                value=yield_obj['value'],
                type=yield_obj['type'],
            ).first()

            if not dividend:
                dividend = StockDividends.objects.create(
                    stock=stock,
                    ex_date=yield_obj['ex_date'],
                    pay_date=yield_obj['pay_date'],
                    value=yield_obj['value'],
                    effective_value=yield_obj['effective_value'],
                    type=yield_obj['type'],
                )
                dividend.save()

    return redirect(reverse_lazy('index'))


def load_documents(request):
    def load_stock_documents(stock):
        document_list = get_document_list(stock.symbol, stock.type)
        for document_obj in document_list:
            document = stock.documents.filter(
                date=document_obj['date'],
                description=document_obj['description'],
                url=document_obj['url'],
            ).first()

            if not document:
                document = StockDocument.objects.create(
                    stock=stock,
                    date=document_obj['date'],
                    description=document_obj['description'],
                    url=document_obj['url'],
                )
                document.save()

    stock_id = request.GET['stock'] if 'stock' in request.GET else 0
    stocks = Stock.objects.filter(id=stock_id)
    if stock_id == 0:
        stocks = Stock.objects.all()

    for stock in stocks:
        load_stock_documents(stock)

    return redirect(reverse_lazy('index'))


def launch_dividends(request):
    wallet = request.GET['wallet'] if 'wallet' in request.GET else 0
    stock = request.GET['stock'] if 'stock' in request.GET else 0

    stocks = WalletStock.objects.filter(wallet_id=wallet)
    if stock != 0:
        stocks.filter(stock_id=stock)

    for stock in stocks:
        launch_dividends_transactions(wallet, stock.id)

    response = redirect(reverse_lazy('index'))
    response['Location'] += '?wallet=' + wallet
    return response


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
    ]
    class_view = StockClassView


class StockViewView(CrudViewView):
    model = Stock
    form_class = StockViewForm
    class_view = StockClassView
    context_object_name = 'stock'
    template_name = 'stock/view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        dividends = WalletDividend.objects.filter(
            wallet_stock__stock=self.object).order_by('transaction__date')

        transactions = WalletTransaction.objects.filter(
            wallet_stock__stock=self.object).order_by('date')

        wallets = WalletStock.objects.prefetch_related(
            Prefetch('dividends', queryset=dividends,
                     to_attr='wallet_dividends'),
            Prefetch('transactions', queryset=transactions,
                     to_attr='wallet_transactions'),
        )

        context['wallets'] = wallets

        documents = StockDocument.objects.filter(
            stock=self.object).order_by('-date')
        context['documents'] = documents

        grid_fields = [
            {'field': 'account', 'label': 'Account'},
            {'field': 'transaction_type', 'label': 'Type'},
            {'field': 'price', 'label': 'Price', 'format': FormatType.CURRENCY},
            {'field': 'quantity', 'label': 'Quantity'},
            {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
            {'field': 'taxes', 'label': 'Taxes', 'format': FormatType.CURRENCY},
        ]
        context['grid_fields'] = grid_fields

        grid_dividend_fields = [
            {'field': 'dividend.ex_date', 'label': 'Ex date',
                'format': FormatType.DATE},
            {'field': 'transaction.date', 'label': 'Pay date',
                'format': FormatType.DATE},
            {'field': 'transaction.amount', 'label': 'Value',
                'format': FormatType.CURRENCY},
        ]
        context['grid_dividend_fields'] = grid_dividend_fields

        grid_document_fields = [
            {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
            {'field': 'description', 'label': 'Description'},
            {'field': 'url', 'label': 'URL', 'format': FormatType.LINK},
        ]
        context['grid_document_fields'] = grid_document_fields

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
        {'field': 'price', 'label': 'Price', 'format': FormatType.CURRENCY},
        {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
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


class StockDividendsClassView(CrudClassView):
    model = StockDividends
    form_class = StockDividendsForm
    success_url = reverse_lazy('stockdividends-list')

    list_class_view_name = 'StockDividendsListView'
    create_class_view_name = 'StockDividendsCreateView'
    update_class_view_name = 'StockDividendsUpdateView'
    delete_class_view_name = 'StockDividendsDeleteView'


class StockDividendsListView(CrudListView):
    model = StockDividends
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'ex_date', 'label': 'Ex. Date', 'format': FormatType.DATE},
        {'field': 'pay_date', 'label': 'Pay Date', 'format': FormatType.DATE},
        {'field': 'value', 'label': 'Value', 'format': FormatType.CURRENCY},
        {'field': 'effective_value', 'label': 'Effective value',
            'format': FormatType.CURRENCY},
        {'field': 'type', 'label': 'Type'},
    ]
    class_view = StockDividendsClassView

    def get_ordering(self):
        return ['stock', 'pay_date']


class StockDividendsCreateView(CrudCreateView):
    model = StockDividends
    form_class = StockDividendsForm
    class_view = StockDividendsClassView


class StockDividendsUpdateView(CrudUpdateView):
    model = StockDividends
    form_class = StockDividendsForm
    class_view = StockDividendsClassView


class StockDividendsDeleteView(CrudDeleteView):
    model = StockDividends
    class_view = StockDividendsClassView


class StockInfoClassView(CrudClassView):
    model = StockInfo
    form_class = StockInfoForm
    success_url = reverse_lazy('stockinfo-list')

    list_class_view_name = 'StockInfoListView'
    create_class_view_name = 'StockInfoCreateView'
    update_class_view_name = 'StockInfoUpdateView'
    delete_class_view_name = 'StockInfoDeleteView'


class StockInfoListView(CrudListView):
    model = StockInfo
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'market_cap', 'label': 'Market Cap',
            'format': FormatType.CURRENCY},
    ]
    class_view = StockInfoClassView

    def get_ordering(self):
        return ['stock']


class StockInfoCreateView(CrudCreateView):
    model = StockInfo
    form_class = StockInfoForm
    class_view = StockInfoClassView


class StockInfoUpdateView(CrudUpdateView):
    model = StockInfo
    form_class = StockInfoForm
    class_view = StockInfoClassView


class StockInfoDeleteView(CrudDeleteView):
    model = StockInfo
    class_view = StockInfoClassView


class StockDocumentClassView(CrudClassView):
    model = StockDocument
    form_class = StockDocumentForm
    success_url = reverse_lazy('stockdocument-list')

    list_class_view_name = 'StockDocumentListView'
    create_class_view_name = 'StockDocumentCreateView'
    update_class_view_name = 'StockDocumentUpdateView'
    delete_class_view_name = 'StockDocumentDeleteView'


class StockDocumentListView(CrudListView):
    model = StockDocument
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'stock.symbol', 'label': 'Stock'},
        {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
        {'field': 'description', 'label': 'Description'},
        {'field': 'url', 'label': 'URL', 'format': FormatType.LINK},
    ]
    class_view = StockDocumentClassView

    def get_ordering(self):
        return ['-date']


class StockDocumentCreateView(CrudCreateView):
    model = StockDocument
    form_class = StockDocumentForm
    class_view = StockDocumentClassView


class StockDocumentUpdateView(CrudUpdateView):
    model = StockDocument
    form_class = StockDocumentForm
    class_view = StockDocumentClassView


class StockDocumentDeleteView(CrudDeleteView):
    model = StockDocument
    class_view = StockDocumentClassView


class WalletClassView(CrudClassView):
    model = Wallet
    form_class = WalletForm
    success_url = reverse_lazy('wallet-list')

    list_class_view_name = 'WalletListView'
    view_class_view_name = 'WalletViewView'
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


class WalletViewView(CrudViewView):
    model = Wallet
    form_class = WalletViewForm
    class_view = WalletClassView
    context_object_name = 'wallet'
    template_name = 'wallet/view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        sub_last_price = StockPrice.objects.filter(
            stock=OuterRef('stock__pk'),
            date__lte=date.today()
        ).order_by('-date')

        sub_quantity = WalletTransaction.objects.filter(
            wallet_stock=OuterRef('id'),
            date__lte=date.today()
        ).annotate(
            dummy_group_by=Value(1)
        ).values(
            'dummy_group_by'
        ).annotate(
            quantity=(
                Coalesce(Sum('quantity', filter=Q(transaction_type=WalletTransaction.BUY)), 0) -
                Coalesce(Sum('quantity', filter=Q(
                    transaction_type=WalletTransaction.SELL)), 0)
            ),
        )

        wallet_stocks = WalletStock.objects.filter(
            wallet=self.object
        ).annotate(
            last_price=Subquery(sub_last_price.values('price')[:1]),
            quantity=Subquery(sub_quantity.values('quantity')[:1]),
            pm=Subquery(sub_quantity.values('pm')[:1]),
        ).annotate(
            total=F('last_price')*F('quantity')
        ).filter(
            quantity__gt=0,
        ).order_by('stock__symbol')

        wallet_projections = WalletProjection.objects.filter(
            wallet=self.object
        )

        total_wallet = 0
        for stock in wallet_stocks:
            total_wallet += stock.total

        wallet_stocks = wallet_stocks.annotate(
            percent=F('total')/(total_wallet/100),
        )

        wallet_projections_fields = [
            {'field': 'id', 'label': '#'},
            {'field': 'stock_type', 'label': 'Stock type'},
            {'field': 'percent', 'label': '% projection',
                'format': FormatType.PERCENT},
        ]
        context['wallet_projections'] = wallet_projections
        context['wallet_projections_fields'] = wallet_projections_fields

        wallet_stocks_fields = [
            {'field': 'id', 'label': '#'},
            {'field': 'stock', 'label': 'Stock'},
            {'field': 'quantity', 'label': 'Quantity', 'format': FormatType.INTEGER},
            {'field': 'pm', 'label': 'PM', 'format': FormatType.CURRENCY},
            {'field': 'last_price', 'label': 'Last price',
                'format': FormatType.CURRENCY},
            {'field': 'total', 'label': 'Total', 'format': FormatType.CURRENCY},
            {'field': 'percent_projection', 'label': '% projection',
                'format': FormatType.PERCENT},
            {'field': 'percent', 'label': '% now', 'format': FormatType.PERCENT},
        ]
        context['wallet_stocks'] = wallet_stocks
        context['wallet_stocks_fields'] = wallet_stocks_fields

        return context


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


class WalletProjectionClassView(CrudClassView):
    model = WalletProjection
    form_class = WalletProjectionForm
    success_url = reverse_lazy('walletprojection-list')

    list_class_view_name = 'WalletProjectionListView'
    create_class_view_name = 'WalletProjectionCreateView'
    update_class_view_name = 'WalletProjectionUpdateView'
    delete_class_view_name = 'WalletProjectionDeleteView'


class WalletProjectionListView(CrudListView):
    model = WalletProjection
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'wallet', 'label': 'Wallet'},
        {'field': 'stock_type', 'label': 'Stock type'},
        {'field': 'percent', 'label': '% projection', 'format': FormatType.PERCENT},
    ]
    class_view = WalletProjectionClassView


class WalletProjectionCreateView(CrudCreateView):
    model = WalletProjection
    form_class = WalletProjectionForm
    class_view = WalletProjectionClassView


class WalletProjectionUpdateView(CrudUpdateView):
    model = WalletProjection
    form_class = WalletProjectionForm
    class_view = WalletProjectionClassView


class WalletProjectionDeleteView(CrudDeleteView):
    model = WalletProjection
    class_view = WalletProjectionClassView


class WalletStockClassView(CrudClassView):
    model = WalletStock
    form_class = WalletStockForm
    success_url = reverse_lazy('walletstock-list')

    list_class_view_name = 'WalletStockListView'
    create_class_view_name = 'WalletStockCreateView'
    update_class_view_name = 'WalletStockUpdateView'
    delete_class_view_name = 'WalletStockDeleteView'


class WalletStockListView(CrudListView):
    model = WalletStock
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'wallet', 'label': 'Wallet'},
        {'field': 'stock', 'label': 'Stock'},
        {'field': 'percent_projection', 'label': '% projection',
            'format': FormatType.PERCENT},
    ]
    class_view = WalletStockClassView


class WalletStockCreateView(CrudCreateView):
    model = WalletStock
    form_class = WalletStockForm
    class_view = WalletStockClassView


class WalletStockUpdateView(CrudUpdateView):
    model = WalletStock
    form_class = WalletStockForm
    class_view = WalletStockClassView


class WalletStockDeleteView(CrudDeleteView):
    model = WalletStock
    class_view = WalletStockClassView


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
        {'field': 'wallet_stock.wallet', 'label': 'Wallet'},
        {'field': 'wallet_stock.stock', 'label': 'Stock'},
        {'field': 'account', 'label': 'Account'},
        {'field': 'transaction_type', 'label': 'Type'},
        {'field': 'price', 'label': 'Price', 'format': FormatType.CURRENCY},
        {'field': 'quantity', 'label': 'Quantity'},
        {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
        {'field': 'taxes', 'label': 'Taxes', 'format': FormatType.CURRENCY},
        {'field': 'pm', 'label': 'PM', 'format': FormatType.CURRENCY},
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


class WalletDividendClassView(CrudClassView):
    model = WalletDividend
    success_url = reverse_lazy('walletdividend-list')
    list_class_view_name = 'WalletDividendListView'


class WalletDividendListView(CrudListView):
    model = WalletDividend
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'wallet_stock.wallet', 'label': 'Wallet'},
        {'field': 'dividend.stock.symbol', 'label': 'Stock'},
        {'field': 'transaction.date', 'label': 'Date', 'format': FormatType.DATE},
        {'field': 'transaction.amount', 'label': 'Value',
            'format': FormatType.CURRENCY},
    ]
    class_view = WalletDividendClassView
    ordering = ['dividend__stock__symbol', 'transaction__date']
