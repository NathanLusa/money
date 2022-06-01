from rest_framework import serializers

from investiment.models import Stock, StockPrice, Wallet, WalletTransaction


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__'


class StockPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockPrice
        fields = ['price', 'date', ]


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = '__all__'


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalletTransaction
        fields = ['stock', 'account', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes', ]
