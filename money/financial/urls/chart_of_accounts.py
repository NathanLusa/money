from django.urls import path

from ..views import ChartOfAccountListView, ChartOfAccountCreateView, ChartOfAccountUpdateView, ChartOfAccountDeleteView


urlpatterns = [
    path('', ChartOfAccountListView.as_view(), name='chart-of-account-list'),
    path('create', ChartOfAccountCreateView.as_view(),
         name='chart-of-account-create'),
    path('<int:pk>', ChartOfAccountUpdateView.as_view(),
         name='chart-of-account-update'),
    path('delete/<int:pk>', ChartOfAccountDeleteView.as_view(),
         name='chart-of-account-delete'),
]
