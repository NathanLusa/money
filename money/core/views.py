import importlib

from django.shortcuts import render
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from financial.models import Account


def index(request):
    # stock_transactions = StockTransaction.objects.all().select_related('stock')
    stocks_positions = []
    accounts = Account.objects.all()

    # return render(request, "index.html", context={'transactions': stock_transactions})
    return render(request, "index.html", context={'transactions': stocks_positions, 'accounts': accounts})


class CrudClassView():
    model = None
    form_class = None
    success_url = None

    list_class_view_name = None
    view_class_view_name = None
    create_class_view_name = None
    update_class_view_name = None
    delete_class_view_name = None

    def __init__(self):
        # self.model = self.model()
        # self.form_class = self.form_class()
        # self.success_url = self.success_url()

        self.model_label = self.model._meta.verbose_name_plural.title()
        self.list_url_name = self.model._meta.model_name + \
            '-list' if self.list_class_view_name else None
        self.view_url_name = self.model._meta.model_name + \
            '-view' if self.view_class_view_name else None
        self.create_url_name = self.model._meta.model_name + \
            '-create' if self.create_class_view_name else None
        self.update_url_name = self.model._meta.model_name + \
            '-update' if self.update_class_view_name else None
        self.delete_url_name = self.model._meta.model_name + \
            '-delete' if self.delete_class_view_name else None

        module = importlib.import_module(self.__module__)

        self.list_class_view = getattr(
            module, self.list_class_view_name) if self.list_class_view_name else None
        self.view_class_view = getattr(
            module, self.view_class_view_name) if self.view_class_view_name else None
        self.create_class_view = getattr(
            module, self.create_class_view_name) if self.create_class_view_name else None
        self.update_class_view = getattr(
            module, self.update_class_view_name) if self.update_class_view_name else None
        self.delete_class_view = getattr(
            module, self.delete_class_view_name) if self.delete_class_view_name else None


class CrudListView(ListView):
    template_name = 'forms/list.html'
    class_view = None
    ordering = ['pk']
    paginate_by = 20

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        paginator = context['paginator']
        page_object = context['page_obj']
        page_object.adjusted_elided_pages = paginator.get_elided_page_range(
            page_object.number)

        context['page_obj'] = page_object
        return context

    def get_model_label(self):
        return self.model._meta.verbose_name_plural.title()

    def get_success_url(self):
        if self.class_view:
            return self.class_view.success_url
        return super().get_success_url()


class CrudViewView(UpdateView):
    template_name = 'forms/view.html'
    class_view = None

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
