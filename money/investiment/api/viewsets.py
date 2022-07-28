from rest_framework import viewsets

from investiment.models import Stock, StockPrice, StockDividends, StockInfo, StockDocument, Wallet, WalletStock, WalletTransaction
from .serializers import StockSerializer, StockPriceSerializer, StockDividendsSerializer, StockInfoSerializer, StockDocumentSerializer, \
    WalletSerializer, WalletStockSerializer, WalletTransactionSerializer


class StockViewSet(viewsets.ModelViewSet):
    queryset = Stock.objects.all()
    serializer_class = StockSerializer


class StockPriceViewSet(viewsets.ModelViewSet):
    serializer_class = StockPriceSerializer

    def get_queryset(self):
        return StockPrice.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])


class StockDividendsViewSet(viewsets.ModelViewSet):
    serializer_class = StockDividendsSerializer

    def get_queryset(self):
        return StockDividends.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])


class StockInfoViewSet(viewsets.ModelViewSet):
    serializer_class = StockInfoSerializer

    def get_queryset(self):
        return StockInfo.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])


class StockDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = StockDocumentSerializer

    def get_queryset(self):
        return StockDocument.objects.filter(stock=self.kwargs['stock_pk'])

    def perform_create(self, serializer):
        serializer.save(stock_id=self.kwargs['stock_pk'])


class WalletViewSet(viewsets.ModelViewSet):
    queryset = Wallet.objects.all()
    serializer_class = WalletSerializer


class WalletStockViewSet(viewsets.ModelViewSet):
    serializer_class = WalletStockSerializer

    def get_queryset(self):
        return WalletStock.objects.filter(wallet=self.kwargs['wallet_pk'])

    def perform_create(self, serializer):
        serializer.save(wallet_id=self.kwargs['wallet_pk'])


class WalletTransactionViewSet(viewsets.ModelViewSet):
    serializer_class = WalletTransactionSerializer

    def get_queryset(self):
        return WalletTransaction.objects.filter(wallet_stock__wallet=self.kwargs['wallet_pk'])
