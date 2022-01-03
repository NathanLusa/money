from django.shortcuts import render
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from investiment.facade import get_stocks_positions
from financial.models import Account


def index(request):
    # stock_transactions = StockTransaction.objects.all().select_related('stock')
    stocks_positions = get_stocks_positions()
    accounts = Account.objects.all()

    # return render(request, "index.html", context={'transactions': stock_transactions})
    return render(request, "index.html", context={'transactions': stocks_positions, 'accounts': accounts})


class CrudCreateView(CreateView):
    template_name = 'forms/create.html'


class CrudUpdateView(UpdateView):
    template_name = 'forms/update.html'


class CrudDeleteView(DeleteView):
    template_name = 'forms/delete.html'
