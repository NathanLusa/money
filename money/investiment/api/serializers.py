from rest_framework import serializers

from investiment.models import Stock, StockPrice, StockTransaction


class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = '__all__'


class StockPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockPrice
        fields = '__all__'


# class StockTransactionSerializer(serializers.HyperlinkedModelSerializer):
class StockTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockTransaction
        fields = '__all__'
