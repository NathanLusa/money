from django.db.models import F

from rest_framework import status, viewsets
from rest_framework.response import Response

from financial.models import Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail
from .serializers import AccountSerializer, TransactionSerializer, TransferSerializer, ChartOfAccountSerializer, ChartOfAccountDetailSerializer


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data, many=isinstance(request.data, list))
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer

    def get_queryset(self):
        return Transaction.objects.filter(account=self.kwargs['account_pk'])

    def perform_create(self, serializer):
        serializer.save(account_id=self.kwargs['account_pk'])


class TransferViewSet(viewsets.ModelViewSet):
    serializer_class = TransferSerializer

    def get_queryset(self):
        transfers = Transfer.objects.filter(
            from_transaction__account=self.kwargs['account_pk']
        ).annotate(
            account_origin=F('from_transaction__account'),
            account_destination=F('to_transaction__account'),
            amount=F('from_transaction__amount'),
            description=F('from_transaction__description'),
            date=F('from_transaction__date'),
            status=F('from_transaction__status'),
        )

        return transfers


class ChartOfAccountViewSet(viewsets.ModelViewSet):
    queryset = ChartOfAccount.objects.all()
    serializer_class = ChartOfAccountSerializer


class ChartOfAccountDetailViewSet(viewsets.ModelViewSet):
    serializer_class = ChartOfAccountDetailSerializer

    def get_queryset(self):
        return ChartOfAccountDetail.objects.filter(chart_of_account=self.kwargs['chart_of_account_pk'])
