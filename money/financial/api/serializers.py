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


class TransferSerializer(serializers.Serializer):
    account_origin = serializers.IntegerField()
    account_destination = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    description = serializers.CharField(max_length=200)
    date = serializers.DateField()
    status = serializers.CharField(max_length=20)
    # chart_of_account_detail_origin = serializers.IntegerField()
    # chart_of_account_detail_destination = serializers.IntegerField()
    # type

    def validate(self, data):
        """
        Validação geral dos valores e descrições
        """
        return data

    def create(self, validated_data):
        # validated_data['account_origin']
        # validated_data['account_destination']
        # validated_data['amount']
        # validated_data['description']
        # validated_data['date']
        # validated_data['status']
        transaction_origin = Transaction(
            account_id=validated_data['account_origin'],
            # account_destination = validated_data['account_destination'],
            amount=validated_data['amount'],
            description=validated_data['description'],
            date=validated_data['date'],
            status=validated_data['status'],
            type=Transaction.DEBIT
        )
        transaction_origin.save()

        transaction_destination = Transaction(
            account_id=validated_data['account_destination'],
            amount=validated_data['amount'],
            description=validated_data['description'],
            date=validated_data['date'],
            status=validated_data['status'],
            type=Transaction.CREDIT
        )
        transaction_destination.save()

        transfer = Transfer(
            from_transaction=transaction_origin,
            to_transaction=transaction_destination
        )
        transfer.save()

        return validated_data


class ChartOfAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartOfAccount
        fields = '__all__'


class ChartOfAccountDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChartOfAccountDetail
        fields = '__all__'
