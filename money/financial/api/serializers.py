from rest_framework import serializers

from financial.models import Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail


class AccountSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'


class TransactionSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'


class TransferSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Transfer
        fields = '__all__'


class ChartOfAccountSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = ChartOfAccount
        fields = '__all__'


class ChartOfAccountDetailSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = ChartOfAccountDetail
        fields = '__all__'
