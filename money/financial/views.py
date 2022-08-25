from django.forms.models import inlineformset_factory
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.core.paginator import Paginator

from .forms import AccountForm, AccountViewForm, ChartOfAccountForm, ChartOfAccountDetailForm, TransactionForm, TransactionInlineForm, TransferForm
from .models import Account, ChartOfAccount, ChartOfAccountDetail, Transaction, Transfer
from core.enums import FormatType
from core.views import CrudListView, CrudViewView, CrudCreateView, CrudUpdateView, CrudDeleteView, CrudClassView
from investiment.models import WalletTransaction


def account_formset(request):
    account_filter = request.GET['account'] if 'account' in request.GET else '1'
    page = request.GET['page'] if 'page' in request.GET else 1

    account = Account.objects.get(id=account_filter)
    transaction_inlineformset = inlineformset_factory(
        Account, Transaction, form=TransactionInlineForm, extra=0, can_delete=False)
    context = {}

    if request.method == 'POST':
        forms = AccountForm(request.POST, instance=account, prefix='main')
        formset = transaction_inlineformset(
            request.POST, instance=account, prefix='product')

        print(forms.is_valid(), formset.is_valid())
        if forms.is_valid() and formset.is_valid():
            forms = forms.save(commit=False)
            forms.save()
            formset.save()
            return redirect(reverse_lazy('index'))

    else:
        transactions = Transaction.objects.filter(
            account=account).order_by('date')
        paginator = Paginator(transactions, 15)
        objects = paginator.page(page)
        objects.adjusted_elided_pages = paginator.get_elided_page_range(
            objects.number)

        page_query = transactions.filter(
            id__in=[object.id for object in objects])

        forms = AccountForm(instance=account, prefix='main')
        formset = transaction_inlineformset(
            instance=account, prefix='product', queryset=page_query)

        context = {
            'forms': forms,
            'formset': formset,
            'page_obj': objects,
            'paginator': paginator,
            'is_paginated': paginator.num_pages > 1
        }

    return render(request, 'account_formset.html', context)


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
    form_class = AccountViewForm
    class_view = AccountClassView
    context_object_name = 'account'
    template_name = 'account/view.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        all_transactions = Transaction.objects.filter(
            account=context['object']
        ).add_total_debit().add_total_credit().order_by('date')

        context['transactions'] = all_transactions.only_transactions()
        context['dividends'] = all_transactions.only_dividends()

        context['grid_fields_transaction'] = [
            {'field': 'id', 'label': '#'},
            {'field': 'description', 'label': 'Description'},
            {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
            {'field': 'amount', 'label': 'Amount', 'format': FormatType.CURRENCY},
            {'field': 'credit', 'label': 'Credit', 'format': FormatType.CURRENCY},
            {'field': 'debit', 'label': 'Debit', 'format': FormatType.CURRENCY},
            {'field': 'status', 'label': 'Status'},
            {'field': 'type', 'label': 'Type'},
        ]

        context['grid_fields_dividend'] = [
            {'field': 'id', 'label': '#'},
            {'field': 'walletdividend.dividend.stock.symbol', 'label': 'Stock'},
            {'field': 'walletdividend.dividend.ex_date',
                'label': 'Ex date', 'format': FormatType.DATE},
            # {'field': 'description', 'label': 'Description'},
            {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
            {'field': 'amount', 'label': 'Amount', 'format': FormatType.CURRENCY},
            {'field': 'status', 'label': 'Status'},
            {'field': 'type', 'label': 'Type'},
        ]

        wallet_transactions = WalletTransaction.objects.filter(
            account=context['object']
        ).add_total_buy().add_total_sell().order_by('wallet_stock__stock__symbol', 'date')

        context['wallet_transactions'] = wallet_transactions
        context['grid_fields_wallet_transactions'] = [
            {'field': 'id', 'label': '#'},
            {'field': 'wallet_stock.wallet', 'label': 'Wallet'},
            {'field': 'wallet_stock.stock', 'label': 'Stock'},
            {'field': 'transaction_type', 'label': 'Type'},
            {'field': 'price', 'label': 'Price'},
            {'field': 'quantity', 'label': 'Quantity'},
            {'field': 'date', 'label': 'Date', 'format': FormatType.DATE},
            {'field': 'taxes', 'label': 'Taxes'},
            {'field': 'sell', 'label': 'Credit', 'format': FormatType.CURRENCY},
            {'field': 'buy', 'label': 'Debit', 'format': FormatType.CURRENCY},
        ]

        all_transactions = all_transactions.add_aggregate_balance()
        wallet_transactions = wallet_transactions.add_aggregate_balance()

        context['balance'] = all_transactions['balance'] + \
            wallet_transactions['balance']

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


class TransferClassView(CrudClassView):
    model = Transfer
    form_class = TransferForm
    success_url = reverse_lazy('transfer-list')

    list_class_view_name = 'TransferListView'
    # create_class_view_name = 'TransferCreateView'
    # update_class_view_name = 'TransferUpdateView'
    delete_class_view_name = 'TransferDeleteView'


class TransferListView(CrudListView):
    model = Transfer
    grid_fields = [
        {'field': 'id', 'label': '#'},
        {'field': 'from_transaction', 'label': 'Account Origin'},
        {'field': 'to_transaction', 'label': 'Account Destination'},
    ]
    class_view = TransferClassView


class TransferDeleteView(CrudDeleteView):
    model = Transfer
    class_view = TransferClassView

    def form_valid(self, form):
        print('delete')
        self.object.from_transaction.delete()
        self.object.to_transaction.delete()
        return super().form_valid(form)
