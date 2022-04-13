from rest_framework import viewsets

from investiment.models import Stock, StockPrice, StockTransaction
from .serializers import StockSerializer, StockPriceSerializer, StockTransactionSerializer


class StockViewSet(viewsets.ModelViewSet):
    queryset = Stock.objects.all()
    serializer_class = StockSerializer


class StockPriceViewSet(viewsets.ModelViewSet):
    serializer_class = StockPriceSerializer

    def get_queryset(self):
        return StockPrice.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])


class StockTransactionViewSet(viewsets.ModelViewSet):
    serializer_class = StockTransactionSerializer

    def get_queryset(self):
        return StockTransaction.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])
