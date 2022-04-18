from django.db.models import Sum, Q
from django.db.models.functions import Coalesce

from .models import Stock, StockTransaction, StockPrice


def get_stocks_positions():
    stocks = StockTransaction.objects.filter(
        # stock__symbol='HGLG11'
    ).select_related(
        'stock'
    ).values(
        'stock__symbol',
        'stock__name',
    ).annotate(
        quantity=Coalesce(Sum('quantity', filter=Q(transaction_type=StockTransaction.BUY)), 0) -
        Coalesce(Sum('quantity', filter=Q(
            transaction_type=StockTransaction.SELL)), 0),
    )
    # print(stocks)

    return stocks
