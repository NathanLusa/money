from django.urls import reverse_lazy

from .forms import AccountForm, ChartOfAccountForm, ChartOfAccountDetailForm, TransactionForm
from .models import Account, ChartOfAccount, ChartOfAccountDetail, Transaction
from core.enums import FormatType
from core.views import CrudListView, CrudViewView, CrudCreateView, CrudUpdateView, CrudDeleteView, CrudClassView


class AccountClassView(CrudClassView):
    model = Account
    form_class = AccountForm
    success_url = reverse_lazy('account-list')

    list_class_view_name = 'AccountListView'
    view_class_view_name = 'AccountViewView'
    create_class_view_name = 'AccountCreateView'
    update_class_view_name = 'AccountUpdateView'
    delete_class_view_name = 'AccountDeleteView'


class AccountListView(CrudListView):
    model = Account
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'name', 'label': 'Name'},
        {'field': 'type', 'label': 'Type'},
        {'field': 'status', 'label': 'Status'},
    ]
    class_view = AccountClassView


class AccountViewView(CrudViewView):
    model = Account
    form_class = AccountForm
    class_view = AccountClassView
    context_object_name = 'account'
    template_name = 'account/view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transactions'] = Transaction.objects.filter(
            account=context['object'])
        return context


class AccountCreateView(CrudCreateView):
    model = Account
    form_class = AccountForm
    class_view = AccountClassView


class AccountUpdateView(CrudUpdateView):
    model = Account
    form_class = AccountForm
    class_view = AccountClassView


class AccountDeleteView(CrudDeleteView):
    model = Account
    class_view = AccountClassView


class ChartOfAccountClassView(CrudClassView):
    model = ChartOfAccount
    form_class = ChartOfAccountForm
    success_url = reverse_lazy('chartofaccount-list')

    list_class_view_name = 'ChartOfAccountListView'
    create_class_view_name = 'ChartOfAccountCreateView'
    update_class_view_name = 'ChartOfAccountUpdateView'
    delete_class_view_name = 'ChartOfAccountDeleteView'


class ChartOfAccountListView(CrudListView):
    model = ChartOfAccount
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'name', 'label': 'Name'},
    ]
    class_view = ChartOfAccountClassView


class ChartOfAccountCreateView(CrudCreateView):
    model = ChartOfAccount
    form_class = ChartOfAccountForm
    class_view = ChartOfAccountClassView


class ChartOfAccountUpdateView(CrudUpdateView):
    model = ChartOfAccount
    form_class = ChartOfAccountForm
    class_view = ChartOfAccountClassView


class ChartOfAccountDeleteView(CrudDeleteView):
    model = ChartOfAccount
    class_view = ChartOfAccountClassView


class ChartOfAccountDetailClassView(CrudClassView):
    model = ChartOfAccountDetail
    form_class = ChartOfAccountDetailForm
    success_url = reverse_lazy('chartofaccountdetail-list')

    list_class_view_name = 'ChartOfAccountDetailListView'
    create_class_view_name = 'ChartOfAccountDetailCreateView'
    update_class_view_name = 'ChartOfAccountDetailUpdateView'
    delete_class_view_name = 'ChartOfAccountDetailDeleteView'


class ChartOfAccountDetailListView(CrudListView):
    model = ChartOfAccountDetail
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'code', 'label': 'Code'},
        {'field': 'name', 'label': 'Name'},
        {'field': 'parent_chart_of_account', 'label': 'Parent'},
        {'field': 'chart_of_account', 'label': 'Chart of Account'},
    ]
    class_view = ChartOfAccountDetailClassView

    def get_ordering(self):
        return 'code'


class ChartOfAccountDetailCreateView(CrudCreateView):
    model = ChartOfAccountDetail
    form_class = ChartOfAccountDetailForm
    class_view = ChartOfAccountDetailClassView


class ChartOfAccountDetailUpdateView(CrudUpdateView):
    model = ChartOfAccountDetail
    form_class = ChartOfAccountDetailForm
    class_view = ChartOfAccountDetailClassView


class ChartOfAccountDetailDeleteView(CrudDeleteView):
    model = ChartOfAccountDetail
    class_view = ChartOfAccountDetailClassView


class TransactionClassView(CrudClassView):
    model = Transaction
    form_class = TransactionForm
    success_url = reverse_lazy('transaction-list')

    list_class_view_name = 'TransactionListView'
    create_class_view_name = 'TransactionCreateView'
    update_class_view_name = 'TransactionUpdateView'
    delete_class_view_name = 'TransactionDeleteView'


class TransactionListView(CrudListView):
    model = Transaction
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'account', 'label': 'Account'},
        {'field': 'description', 'label': 'Description'},
        {'field': 'date', 'label': 'Data', 'format': FormatType.DATE},
        {'field': 'amount', 'label': 'Amount', 'format': FormatType.CURRENCY},
        {'field': 'status', 'label': 'Status'},
        {'field': 'type', 'label': 'Type'},
    ]
    class_view = TransactionClassView

    def get_ordering(self):
        return 'date'


class TransactionCreateView(CrudCreateView):
    model = Transaction
    form_class = TransactionForm
    class_view = TransactionClassView


class TransactionUpdateView(CrudUpdateView):
    model = Transaction
    form_class = TransactionForm
    class_view = TransactionClassView


class TransactionDeleteView(CrudDeleteView):
    model = Transaction
    class_view = TransactionClassView
