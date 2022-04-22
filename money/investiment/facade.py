from django.db.models import Sum, Q, Max, OuterRef, Subquery, FloatField, F, Avg
from django.db.models.functions import Coalesce

from .models import Stock, StockTransaction, StockPrice


def get_stocks_positions():
    sub_last_price = StockPrice.objects.filter(
        stock=OuterRef('pk')
    ).order_by(
        '-date'
    )

    stocks = Stock.objects.values(
        'symbol',
        'name',
    ).annotate(
        quantity_buy=Coalesce(Sum('transactions__quantity', filter=Q(
            transactions__transaction_type=StockTransaction.BUY)), 0),
        quantity_sell=Coalesce(Sum('transactions__quantity', filter=Q(
            transactions__transaction_type=StockTransaction.SELL)), 0),
        quantity=(F('quantity_buy') - F('quantity_sell')),
    ).annotate(
        last_price=Subquery(sub_last_price.values('price')[:1]),
    ).annotate(
        buy_value=Coalesce(Sum(
            F('transactions__quantity') *
            (F('transactions__price') +
             (F('transactions__taxes')/F('transactions__quantity'))),
            filter=Q(transactions__transaction_type=StockTransaction.BUY),
            output_field=FloatField()), 0.0),
    ).annotate(
        pm=Coalesce(F('buy_value') / F('quantity_buy'), 0.0)
    )
    # print(stocks.query)
    return stocks
