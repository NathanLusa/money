from django.forms.fields import CharField

from core.forms import BaseModelForm, BaseViewForm
from core.fields import DateField

from .models import Account, ChartOfAccount, ChartOfAccountDetail, Transaction, Transfer


class AccountForm(BaseModelForm):
    class Meta:
        model = Account
        fields = ['name', 'type', 'status']


class AccountViewForm(BaseViewForm, AccountForm):
    form_class = AccountForm


class ChartOfAccountForm(BaseModelForm):
    class Meta:
        model = ChartOfAccount
        fields = ['name']


class ChartOfAccountDetailForm(BaseModelForm):
    class Meta:
        model = ChartOfAccountDetail
        fields = ['chart_of_account',
                  'parent_chart_of_account', 'name', 'code']


class TransactionForm(BaseModelForm):

    date = DateField()

    class Meta:
        model = Transaction
        fields = ['account', 'amount', 'description',
                  'date', 'chart_of_account_detail', 'status', 'type']


class TransactionInlineForm(BaseModelForm):

    date = DateField()
    description = CharField()

    class Meta:
        model = Transaction
        fields = ['account', 'description', 'amount',
                  'date', 'chart_of_account_detail', 'status', 'type']


class TransferForm(BaseModelForm):
    class Meta:
        model = Transfer
        fields = '__all__'
