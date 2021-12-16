from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy


from .models import Account
from .forms import AccountForm


class AccountListView(ListView):
    model = Account
    template_name = 'accounts/account-list.html'
    context_object_name = 'accounts'


class AccountCreateView(CreateView):
    model = Account
    form_class = AccountForm
    template_name = 'accounts/account-create.html'
    success_url = reverse_lazy('account-list')


class AccountUpdateView(UpdateView):
    model = Account
    form_class = AccountForm
    template_name = 'accounts/account-update.html'
    success_url = reverse_lazy('account-list')


class AccountDeleteView(DeleteView):
    model = Account
    success_url = reverse_lazy('account-list')
    template_name = 'delete-form.html'
