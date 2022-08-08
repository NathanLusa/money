from datetime import date

from django.apps import apps
from django.db.models import Sum, Q, FloatField
from django.db.models.functions import Coalesce

from core.models import BaseQuerySet


class AccountQuerySet(BaseQuerySet):
    pass


class TransactionQuerySet(BaseQuerySet):
    def _get_transaction_model(self):
        return apps.get_model('financial.Transaction')

    def add_total_debit(self):
        transaction_model = self._get_transaction_model()
        total_debit = Coalesce(Sum('amount', filter=Q(
            type=transaction_model.DEBIT), output_field=FloatField()), 0.00)
        return self.annotate(debit=total_debit)

    def add_total_credit(self):
        transaction_model = self._get_transaction_model()
        total_credit = Coalesce(Sum('amount', filter=Q(
            type=transaction_model.CREDIT), output_field=FloatField()), 0.00)
        return self.annotate(credit=total_credit)

    def only_transactions(self):
        return self.filter(walletdividend__isnull=True)

    def only_dividends(self, date_limit=date.today()):
        return self.filter(walletdividend__isnull=False, date__lt=date_limit)

    def add_aggregate_balance(self):
        return self.aggregate(balance=Coalesce(Sum('credit')-Sum('debit'), 0.0))
