from rest_framework import viewsets

from financial.models import Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail
from .serializers import AccountSerializer, TransactionSerializer, TransferSerializer, ChartOfAccountSerializer, ChartOfAccountDetailSerializer


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer


class TransferViewSet(viewsets.ModelViewSet):
    queryset = Transfer.objects.all()
    serializer_class = TransferSerializer


class ChartOfAccountViewSet(viewsets.ModelViewSet):
    queryset = ChartOfAccount.objects.all()
    serializer_class = ChartOfAccountSerializer


class ChartOfAccountDetailViewSet(viewsets.ModelViewSet):
    queryset = ChartOfAccountDetail.objects.all()
    serializer_class = ChartOfAccountDetailSerializer
