from django.db.models import Sum

from .models import StockTransaction


def get_stocks_positions():
    stocks = StockTransaction.objects.filter(
        stock__symbol='HGLG11'
    )
    # .select_related(
    #     'stock'
    # ).values(
    #     'stock__symbol',
    #     'stock__name'
    # ).annotate(
    #     quantity=Sum('quantity')
    # )
    # print(stocks)

    return stocks
