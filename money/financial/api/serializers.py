from rest_framework import serializers

from financial.models import Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail


class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['amount', 'description', 'date',
                  'chart_of_account_detail', 'status', 'type', ]


class TransferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transfer
        fields = '__all__'


class ChartOfAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartOfAccount
        fields = '__all__'


class ChartOfAccountDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartOfAccountDetail
        fields = '__all__'
