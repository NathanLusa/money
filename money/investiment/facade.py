from django.db.models import Sum, Q, OuterRef, Subquery, FloatField, F, Value
from django.db.models.functions import Coalesce

from .models import Stock, StockPrice, Wallet, WalletDividend, WalletTransaction


def get_wallet_stocks_positions(wallet_filter, date_filter, stock_type_filter, only_opened_positions_filter):
    sub_last_price = StockPrice.objects.get_subquery_last_price(
        'stocks__stock__pk', date_filter)
    sub_quantity = WalletTransaction.objects.get_subquery_quantity(
        'stocks__wallet__pk', 'stocks__stock__pk', date_filter)
    sub_yields = WalletDividend.objects.get_subquery_yelds(
        'stocks__wallet__pk', 'stocks__stock__pk', date_filter)

    stock_type_filter = list(x[0] for x in Stock.STOCK_TYPE if x[1]
                             == stock_type_filter or stock_type_filter == '')

    stocks = Wallet.objects.filter(
        pk=wallet_filter,
        stocks__stock__type__in=stock_type_filter,
    ).annotate(
        stock_id=F('stocks__stock__pk'),
        symbol=F('stocks__stock__symbol'),
    ).annotate(
        last_price=Subquery(sub_last_price.values('price')[:1]),
        quantity=Subquery(sub_quantity.values('quantity')[:1]),
        pm=Subquery(sub_quantity.values('pm').order_by('-date', '-pk')[:1]),
    ).annotate(
        cust=F('quantity') * F('pm'),
        total_value=F('last_price') * F('quantity')
    ).annotate(
        total_yield=Subquery(sub_yields.values('total_yield')),
    ).order_by('symbol')

    if only_opened_positions_filter:
        stocks = stocks.filter(quantity__gt=0)

    # print(stocks.query)
    return stocks
