from rest_framework import viewsets

from investiment.models import Stock, StockPrice, StockTransaction, Wallet, WalletTransaction
from .serializers import StockSerializer, StockPriceSerializer, StockTransactionSerializer, WalletSerializer, WalletTransactionSerializer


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


class WalletViewSet(viewsets.ModelViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer


class WalletTransactionViewSet(viewsets.ModelViewSet):
    serializer_class = WalletTransactionSerializer

    def get_queryset(self):
        return WalletTransaction.objects.filter(wallet=self.kwargs['wallet_pk'])

    def perform_create(self, serializer):
        serializer.save(wallet_id=self.kwargs['wallet_pk'])
