from django.urls import path

from ..views import ChartOfAccountDetailListView, ChartOfAccountDetailCreateView, ChartOfAccountDetailUpdateView, ChartOfAccountDetailDeleteView


urlpatterns = [
    path('', ChartOfAccountDetailListView.as_view(),
         name='chart-of-account-detail-list'),
    path('create', ChartOfAccountDetailCreateView.as_view(),
         name='chart-of-account-detail-create'),
    path('<int:pk>', ChartOfAccountDetailUpdateView.as_view(),
         name='chart-of-account-detail-update'),
    path('delete/<int:pk>', ChartOfAccountDetailDeleteView.as_view(),
         name='chart-of-account-detail-delete'),
]
