from django.urls import path

from ..views import TransactionListView, TransactionCreateView, TransactionUpdateView, TransactionDeleteView


urlpatterns = [
    path('', TransactionListView.as_view(), name='transaction-list'),
    path('create', TransactionCreateView.as_view(), name='transaction-create'),
    path('<int:pk>', TransactionUpdateView.as_view(), name='transaction-update'),
    path('delete/<int:pk>', TransactionDeleteView.as_view(),
         name='transaction-delete'),
]
