from django.db import models
from django.apps import apps
from django.db.models import Prefetch


class BaseQuerySet(models.QuerySet):
    pass


class WalletQuerySet(BaseQuerySet):
    pass


class WalletStockQuerySet(BaseQuerySet):
    def prefetch_dividends(self, stock_id):
        wallet_dividend_model = apps.get_model('investiment.WalletDividend')
        dividends = wallet_dividend_model.objects.filter(
            wallet_stock__stock=stock_id).order_by('transaction__date')

        return self.prefetch_related(
            Prefetch('dividends', queryset=dividends,
                     to_attr='wallet_dividends'),
        )

    def prefetch_transactions(self, stock_id):
        wallet_transaction_model = apps.get_model(
            'investiment.WalletTransaction')
        transactions = wallet_transaction_model.objects.filter(
            wallet_stock__stock=stock_id).order_by('date')

        return self.prefetch_related(
            Prefetch('transactions', queryset=transactions,
                     to_attr='wallet_transactions'),
        )
