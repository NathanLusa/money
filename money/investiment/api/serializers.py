from rest_framework import serializers

from investiment.models import Stock, StockPrice, StockTransaction


class StockSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__'


class StockPriceSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = StockPrice
        fields = '__all__'


class StockTransactionSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = StockTransaction
        fields = '__all__'
