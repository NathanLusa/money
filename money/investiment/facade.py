from django.db.models import Sum, Q, OuterRef, Subquery, FloatField, F
from django.db.models.functions import Coalesce

from .models import StockPrice, Wallet, WalletTransaction


def get_wallet_stocks_positions(wallet_filter, date_filter):
    sub_last_price = StockPrice.objects.filter(
        stock=OuterRef('transactions__stock__pk'),
        date__lte=date_filter).order_by('-date')
    quantity_sell = Coalesce(Sum('transactions__quantity', filter=Q(
        transactions__transaction_type=WalletTransaction.SELL)), 0)
    quantity_buy = Coalesce(Sum('transactions__quantity', filter=Q(
        transactions__transaction_type=WalletTransaction.BUY)), 0)
    buy_value = Coalesce(Sum(F('transactions__quantity') * (F('transactions__price') + (F('transactions__taxes')/F('transactions__quantity'))),
                             filter=Q(transactions__transaction_type=WalletTransaction.BUY), output_field=FloatField()), 0.0)

    stocks = Wallet.objects.filter(
        pk=wallet_filter,
        transactions__date__lte=date_filter
    ).annotate(
        stock_id=F('transactions__stock__pk'),
        symbol=F('transactions__stock__symbol'),
    ).annotate(
        quantity=(quantity_buy - quantity_sell),
    ).annotate(
        last_price=Subquery(sub_last_price.values('price')[:1]),
    ).annotate(
        pm=Coalesce(buy_value / quantity_buy, 0.0),
        ir_value=F('quantity') * F('pm'),
    ).annotate(
        cust=buy_value,
        total_value=F('last_price') * F('quantity')
    ).order_by('symbol')

    # print(stocks.query)
    return stocks
