from django.db.models import Sum, Q, Max, OuterRef, Subquery, F
from django.db.models.functions import Coalesce

from .models import Stock, StockTransaction, StockPrice


def get_stocks_positions():
    # stocks = StockTransaction.objects.filter(
    #     # stock__symbol='HGLG11'
    # ).select_related(
    #     'stock'
    # ).values(
    #     'stock__symbol',
    #     'stock__name',
    # ).annotate(
    #     quantity=Coalesce(Sum('quantity', filter=Q(transaction_type=StockTransaction.BUY)), 0) -
    #     Coalesce(Sum('quantity', filter=Q(
    #         transaction_type=StockTransaction.SELL)), 0),
    # )

    sub = StockPrice.objects.filter(
        stock=OuterRef('stock_id')
    ).order_by(
        '-date'
    ).values(
        'pk',
    )

    last_prices = StockPrice.objects.values(
        'stock__symbol',
    ).annotate(
        max_date=Subquery(sub.values('pk')[:1])
    )
    print(last_prices.query)

# SELECT "investiment_stock"."symbol",
#                  (SELECT U0."id"
# 				     FROM "investiment_stockprice" U0
# 				 WHERE U0."stock_id" = ("investiment_stockprice"."stock_id")
# 				  order by U0."date" desc
# 				  LIMIT 1) AS "max_date"
#   FROM "investiment_stockprice"
#   INNER JOIN "investiment_stock" ON ("investiment_stockprice"."stock_id" = "investiment_stock"."id")
# group by investiment_stock.symbol

    stocks = Stock.objects.all().values(
        'symbol',
        'name',
    ).annotate(
        quantity=Coalesce(Sum('transactions__quantity', filter=Q(transactions__transaction_type=StockTransaction.BUY)), 0) -
        Coalesce(Sum('transactions__quantity', filter=Q(
            transactions__transaction_type=StockTransaction.SELL)), 0),
        # ).annotate(
        #     last_price=Max('prices__date'),
    )
    # print(stocks.query)

    return stocks
