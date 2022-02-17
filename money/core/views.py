import importlib

from django.shortcuts import render
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from investiment.facade import get_stocks_positions
from financial.models import Account


def index(request):
    # stock_transactions = StockTransaction.objects.all().select_related('stock')
    stocks_positions = get_stocks_positions()
    accounts = Account.objects.all()

    # return render(request, "index.html", context={'transactions': stock_transactions})
    return render(request, "index.html", context={'transactions': stocks_positions, 'accounts': accounts})


class CrudClassView():
    model = None
    form_class = None
    success_url = None

    list_class_view_name = None
    create_class_view_name = None
    update_class_view_name = None
    delete_class_view_name = None

    def __init__(self):
        # self.model = self.model()
        # self.form_class = self.form_class()
        # self.success_url = self.success_url()

        self.model_label = self.model._meta.verbose_name_plural.title()
        self.list_url_name = self.model._meta.model_name + '-list'
        self.create_url_name = self.model._meta.model_name + '-create'
        self.update_url_name = self.model._meta.model_name + '-update'
        self.delete_url_name = self.model._meta.model_name + '-delete'

        module = importlib.import_module(self.__module__)

        self.list_class_view = getattr(module, self.list_class_view_name)
        self.create_class_view = getattr(module, self.create_class_view_name)
        self.update_class_view = getattr(module, self.update_class_view_name)
        self.delete_class_view = getattr(module, self.delete_class_view_name)


class CrudListView(ListView):
    template_name = 'forms/list.html'
    class_view = None

    def get_model_label(self):
        return self.model._meta.verbose_name_plural.title()

    def get_success_url(self):
        if self.class_view:
            return self.class_view.success_url
        return super().get_success_url()


class CrudCreateView(CreateView):
    template_name = 'forms/create.html'
    class_view = None

    def get_success_url(self):
        if self.class_view:
            return self.class_view.success_url
        return super().get_success_url()


class CrudUpdateView(UpdateView):
    template_name = 'forms/update.html'
    class_view = None

    def get_success_url(self):
        if self.class_view:
            return self.class_view.success_url
        return super().get_success_url()


class CrudDeleteView(DeleteView):
    template_name = 'forms/delete.html'
    class_view = None

    def get_success_url(self):
        if self.class_view:
            return self.class_view.success_url
        return super().get_success_url()
