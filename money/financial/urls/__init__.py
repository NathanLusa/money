from django.urls import path

from ..views import AccountClassView, ChartOfAccountClassView, ChartOfAccountDetailClassView, TransactionClassView


urlpatterns = []
class_view_list = [
    AccountClassView,
    ChartOfAccountClassView,
    ChartOfAccountDetailClassView,
    TransactionClassView
]

for class_view in class_view_list:
    view = class_view()
    urlpatterns.append(path(view.model._meta.model_name,
                       view.list_class_view.as_view(), name=view.list_url_name))
    urlpatterns.append(path(view.model._meta.model_name + '/create',
                       view.create_class_view.as_view(), name=view.create_url_name))
    urlpatterns.append(path(view.model._meta.model_name + '/<int:pk>',
                       view.update_class_view.as_view(), name=view.update_url_name))
    urlpatterns.append(path(view.model._meta.model_name + '/delete/<int:pk>',
                       view.delete_class_view.as_view(), name=view.delete_url_name))
