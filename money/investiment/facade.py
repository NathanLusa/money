from django.db.models import Sum, Q, OuterRef, Subquery, FloatField, F, Value
from django.db.models.functions import Coalesce

from .models import Stock, StockPrice, Wallet, WalletDividend, WalletTransaction


def get_wallet_stocks_positions(wallet_filter, date_filter, stock_type_filter, only_opened_positions_filter):
    sub_last_price = StockPrice.objects.filter(
        stock=OuterRef('stocks__stock__pk'),
        date__lte=date_filter).order_by('-date')
    sub_last_pm = WalletTransaction.objects.filter(
        wallet_stock__wallet=OuterRef('stocks__wallet__pk'),
        wallet_stock__stock=OuterRef('stocks__stock__pk'),
        account=OuterRef('stocks__transactions__account__pk'),
        date__lte=date_filter).order_by('-date').order_by('-pk')

    sub_yields = WalletDividend.objects.filter(
        wallet_stock__wallet=OuterRef('stocks__wallet__pk'),
        wallet_stock__stock=OuterRef('stocks__stock__pk'),
        dividend__stock=OuterRef('stocks__stock__pk'),
        dividend__pay_date__lte=date_filter,
    ).annotate(
        dummy_group_by=Value(1)
    ).values(
        'dummy_group_by'
    ).annotate(
        total_yield=Sum('transaction__amount', output_field=FloatField()),
    ).values(
        'total_yield',
    )

    quantity_sell = Coalesce(Sum('stocks__transactions__quantity', filter=Q(
        stocks__transactions__transaction_type=WalletTransaction.SELL)), 0)
    quantity_buy = Coalesce(Sum('stocks__transactions__quantity', filter=Q(
        stocks__transactions__transaction_type=WalletTransaction.BUY)), 0)
    sell_value = Coalesce(Sum((F('stocks__transactions__quantity') * F('stocks__transactions__price')) + F('stocks__transactions__taxes'),
                              filter=Q(stocks__transactions__transaction_type=WalletTransaction.SELL), output_field=FloatField()), 0.0)
    buy_value = Coalesce(Sum((F('stocks__transactions__quantity') * F('stocks__transactions__price')) + F('stocks__transactions__taxes'),
                             filter=Q(stocks__transactions__transaction_type=WalletTransaction.BUY), output_field=FloatField()), 0.0)

    stock_type_filter = list(x[0] for x in Stock.STOCK_TYPE if x[1]
                             == stock_type_filter or stock_type_filter == '')

    stocks = Wallet.objects.filter(
        pk=wallet_filter,
        stocks__transactions__date__lte=date_filter,
        stocks__stock__type__in=stock_type_filter,
    ).annotate(
        stock_id=F('stocks__stock__pk'),
        symbol=F('stocks__stock__symbol'),
    ).annotate(
        quantity=(quantity_buy - quantity_sell),
    ).annotate(
        last_price=Subquery(sub_last_price.values('price')[:1]),
        pm=Subquery(sub_last_pm.values('pm')[0:1]),
    ).annotate(
        buy_value=buy_value,
        sell_value=sell_value,
        buy_quantity=quantity_buy,
        sell_quantity=quantity_sell,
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
