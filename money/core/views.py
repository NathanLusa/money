from django.shortcuts import render

from investiment.models import StockTransaction
from investiment.facade import get_stocks_positions


def index(request):
    # stock_transactions = StockTransaction.objects.all().select_related('stock')
    stocks_positions = get_stocks_positions()

    # return render(request, "index.html", context={'transactions': stock_transactions})
    return render(request, "index.html", context={'transactions': stocks_positions})
