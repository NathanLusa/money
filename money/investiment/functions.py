from django.core.exceptions import ObjectDoesNotExist
from datetime import datetime
from django.db.models import Q, Min, Sum, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce

from financial.models import Transaction
from .models import StockDividends, WalletStock, WalletTransaction, WalletDividend


def recalc_pm(wallet, account, stock):
    print(wallet, account, stock)
    transactions = WalletTransaction.objects.filter(
        wallet_stock__wallet_id=wallet,
        wallet_stock__stock=stock,
        # account=account,
    ).order_by('date', 'pk')

    last_pm = 0
    total_quantity = 0
    for transaction in transactions:
        if transaction.transaction_type == WalletTransaction.BUY:
            last_total = last_pm * total_quantity
            total = transaction.transaction_price * transaction.quantity
            last_pm = (last_total + total) / \
                (total_quantity + transaction.quantity)
            # breakpoint()
            total_quantity += transaction.quantity
        elif total_quantity == transaction.quantity:
            last_pm = 0
            total_quantity = 0
        else:
            total_quantity -= transaction.quantity

        transaction.pm = last_pm
        WalletTransaction.save(transaction)


def launch_dividends_transactions(wallet, stock):
    quantity_sell = Coalesce(Sum('quantity', filter=Q(
        transaction_type=WalletTransaction.SELL)), 0)
    quantity_buy = Coalesce(Sum('quantity', filter=Q(
        transaction_type=WalletTransaction.BUY)), 0)

    all_transactions_lte = WalletTransaction.objects.filter(
        wallet_stock__wallet=OuterRef('wallet_stock__wallet__pk'),
        wallet_stock__stock=OuterRef('wallet_stock__stock__pk'),
        date__lte=OuterRef('date'),
    ).annotate(
        dummy_group_by=Value(1)
    ).values(
        'dummy_group_by'
    ).annotate(
        quantity=(quantity_buy - quantity_sell),
    ).values(
        'quantity',
    )

    transaction_by_date = WalletTransaction.objects.filter(
        wallet_stock__wallet_id=wallet,
        wallet_stock__stock_id=stock,
    ).values(
        'account',
        'date',
    ).annotate(
        quantity=Subquery(all_transactions_lte.values('quantity')),
    ).order_by(
        'date'
    )

    min_date_wallet_transaction = transaction_by_date.aggregate(
        min_date=Min('date'))['min_date']

    dividends = StockDividends.objects.filter(
        stock_id=stock,
        ex_date__gte=min_date_wallet_transaction,
    )

    wallet_stock = WalletStock.objects.get(wallet_id=wallet, stock_id=stock)
    if not wallet_stock:
        raise ObjectDoesNotExist

    for dividend in dividends:
        if dividend.wallets_dividends.filter(wallet_stock__wallet_id=wallet).count() == 0:
            wallet_transaction = transaction_by_date.filter(
                date__lte=dividend.ex_date).order_by('-date').first() or None
            if wallet_transaction and wallet_transaction['quantity'] > 0:
                transaction = Transaction.objects.create(
                    account_id=wallet_transaction['account'],
                    amount=(wallet_transaction['quantity']
                            * dividend.effective_value),
                    description=f'{dividend.stock.symbol} - {dividend.type} - Ex-date: {datetime.strftime(dividend.ex_date, "%Y/%m/%d")}',
                    date=dividend.pay_date,
                    chart_of_account_detail=None,
                )
                transaction.save()

                wallet_dividend = WalletDividend.objects.create(
                    wallet_stock=wallet_stock,
                    transaction=transaction,
                    dividend=dividend,
                )
                wallet_dividend.save()
