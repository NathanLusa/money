from rest_framework import serializers

from investiment.models import Stock, StockPrice, StockDividends, Wallet, WalletTransaction


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__'


class StockPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockPrice
        fields = ['price', 'date', ]


class StockDividendsSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockDividends
        fields = ['ex_date', 'pay_date', 'value', 'type', ]


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = '__all__'


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalletTransaction
        fields = ['stock', 'account', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes', ]
