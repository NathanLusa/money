from core.forms import BaseModelForm
from .models import Account, ChartOfAccount, Transaction


class AccountForm(BaseModelForm):
    class Meta:
        model = Account
        fields = ['name', 'type', 'status']


class ChartOfAccountForm(BaseModelForm):
    class Meta:
        model = ChartOfAccount
        fields = ['name']


class TransactionForm(BaseModelForm):
    class Meta:
        model = Transaction
        fields = ['account', 'amount', 'description',
                  'date', 'chart_of_account_detail', 'status', 'type']
