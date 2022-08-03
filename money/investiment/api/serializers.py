from rest_framework import serializers

from investiment.models import Stock, StockPrice, StockDividends, StockInfo, StockDocument, Wallet, WalletStock, WalletTransaction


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
        fields = ['ex_date', 'pay_date', 'value', 'effective_value', 'type', ]


class StockInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockInfo
        fields = ['market_cap', ]


class StockDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockDocument
        fields = ['date', 'description', 'url']


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = '__all__'


class WalletStockSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalletStock
        fields = ['id', 'stock', 'percent_projection', ]


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalletTransaction
        fields = ['wallet_stock', 'account', 'transaction_type',
                  'price', 'quantity', 'date', 'taxes', ]
