from django.views.generic.list import ListView
from django.urls import reverse_lazy


from .forms import AccountForm, ChartOfAccountForm, ChartOfAccountDetailForm, TransactionForm
from .models import Account, ChartOfAccount, ChartOfAccountDetail, Transaction
from core.views import CrudCreateView, CrudUpdateView, CrudDeleteView


class AccountListView(ListView):
    model = Account
    template_name = 'accounts/account-list.html'
    context_object_name = 'accounts'


class AccountCreateView(CrudCreateView):
    model = Account
    form_class = AccountForm
    success_url = reverse_lazy('account-list')


class AccountUpdateView(CrudUpdateView):
    model = Account
    form_class = AccountForm
    success_url = reverse_lazy('account-list')


class AccountDeleteView(CrudDeleteView):
    model = Account
    success_url = reverse_lazy('account-list')


class ChartOfAccountListView(ListView):
    model = ChartOfAccount
    template_name = 'chart_of_accounts/chart-of-account-list.html'
    context_object_name = 'chart_of_accounts'


class ChartOfAccountCreateView(CrudCreateView):
    model = ChartOfAccount
    form_class = ChartOfAccountForm
    success_url = reverse_lazy('chart-of-account-list')


class ChartOfAccountUpdateView(CrudUpdateView):
    model = ChartOfAccount
    form_class = ChartOfAccountForm
    success_url = reverse_lazy('chart-of-account-list')


class ChartOfAccountDeleteView(CrudDeleteView):
    model = ChartOfAccount
    success_url = reverse_lazy('chart-of-account-list')


class ChartOfAccountDetailListView(ListView):
    model = ChartOfAccountDetail
    template_name = 'chart_of_accounts/chart-of-account-detail-list.html'
    context_object_name = 'chart_of_accounts_detail'

    def get_ordering(self):
        return 'code'


class ChartOfAccountDetailCreateView(CrudCreateView):
    model = ChartOfAccountDetail
    form_class = ChartOfAccountDetailForm
    success_url = reverse_lazy('chart-of-account-detail-list')


class ChartOfAccountDetailUpdateView(CrudUpdateView):
    model = ChartOfAccountDetail
    form_class = ChartOfAccountDetailForm
    success_url = reverse_lazy('chart-of-account-detail-list')


class ChartOfAccountDetailDeleteView(CrudDeleteView):
    model = ChartOfAccountDetail
    success_url = reverse_lazy('chart-of-account-detail-list')


class TransactionListView(ListView):
    model = Transaction
    template_name = 'transactions/transaction-list.html'
    context_object_name = 'transactions'


class TransactionCreateView(CrudCreateView):
    model = Transaction
    form_class = TransactionForm
    success_url = reverse_lazy('transaction-list')


class TransactionUpdateView(CrudUpdateView):
    model = Transaction
    form_class = TransactionForm
    success_url = reverse_lazy('transaction-list')


class TransactionDeleteView(CrudDeleteView):
    model = Transaction
    success_url = reverse_lazy('transaction-list')
