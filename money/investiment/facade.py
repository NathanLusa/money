from django.db.models import Sum, Q, OuterRef, Subquery, FloatField, F
from django.db.models.functions import Coalesce

from .models import Stock, StockPrice, Wallet, WalletTransaction


def get_wallet_stocks_positions(wallet_filter, date_filter, stock_type_filter, only_opened_positions_filter):
    sub_last_price = StockPrice.objects.filter(
        stock=OuterRef('transactions__stock__pk'),
        date__lte=date_filter).order_by('-date')
    quantity_sell = Coalesce(Sum('transactions__quantity', filter=Q(
        transactions__transaction_type=WalletTransaction.SELL)), 0)
    quantity_buy = Coalesce(Sum('transactions__quantity', filter=Q(
        transactions__transaction_type=WalletTransaction.BUY)), 0)
    sell_value = Coalesce(Sum((F('transactions__quantity') * F('transactions__price')) + F('transactions__taxes'),
                              filter=Q(transactions__transaction_type=WalletTransaction.SELL), output_field=FloatField()), 0.0)
    buy_value = Coalesce(Sum((F('transactions__quantity') * F('transactions__price')) + F('transactions__taxes'),
                             filter=Q(transactions__transaction_type=WalletTransaction.BUY), output_field=FloatField()), 0.0)

    stock_type_filter = list(x[0] for x in Stock.STOCK_TYPE if x[1]
                             == stock_type_filter or stock_type_filter == '')

    stocks = Wallet.objects.filter(
        pk=wallet_filter,
        transactions__date__lte=date_filter,
        transactions__stock__type__in=stock_type_filter,
    ).annotate(
        stock_id=F('transactions__stock__pk'),
        symbol=F('transactions__stock__symbol'),
    ).annotate(
        quantity=(quantity_buy - quantity_sell),
    ).annotate(
        last_price=Subquery(sub_last_price.values('price')[:1]),
    ).annotate(
        pm=Coalesce(buy_value / quantity_buy, 0.0),
        buy_value=buy_value,
        sell_value=sell_value,
        buy_quantity=quantity_buy,
        sell_quantity=quantity_sell,
        # ir_value=F('quantity') * F('pm'),
    ).annotate(
        # cust=buy_value,
        cust=F('quantity') * F('pm'),
        total_value=F('last_price') * F('quantity')
    ).order_by('symbol')

    if only_opened_positions_filter:
        stocks = stocks.filter(quantity__gt=0)

    # print(stocks.query)
    return stocks
