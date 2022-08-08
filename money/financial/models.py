from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models import BaseModel, CrudNameModelMixin

from .managers import AccountManager, TransactionManager
from .querysets import AccountQuerySet, TransactionQuerySet


class ChartOfAccount(CrudNameModelMixin):
    pass


class ChartOfAccountDetail(BaseModel):
    chart_of_account = models.ForeignKey(
        ChartOfAccount, on_delete=models.CASCADE, related_name='accounts')
    parent_chart_of_account = models.ForeignKey(
        'self', on_delete=models.CASCADE, related_name='children_accounts',
        blank=True, null=True)
    name = models.CharField(max_length=255, blank=False, null=False)
    code = models.CharField(max_length=100, blank=False, null=False)

    def __str__(self):
        return f'{self.code} - {self.name}'


class Account(CrudNameModelMixin):
    CHECKING_ACCOUNT, SAVING_ACCOUNT, CREDIT_CARD, INVESTMENT_ACCOUNT = 'Checking', 'Saving', 'Credit Card', 'Investment'
    ACCOUNT_TYPE_CHOICES = (
        (CHECKING_ACCOUNT, _(CHECKING_ACCOUNT)),
        (SAVING_ACCOUNT, _(SAVING_ACCOUNT)),
        (CREDIT_CARD, _(CREDIT_CARD)),
        (INVESTMENT_ACCOUNT, _(INVESTMENT_ACCOUNT)),
    )
    type = models.CharField(
        max_length=20, choices=ACCOUNT_TYPE_CHOICES, default=CHECKING_ACCOUNT)

    PENDING, OPENED, CLOSED, BLOQUED = 'Pending', 'Opened', 'Closed', 'Bloqued'
    STATUS_CHOICES = (
        (PENDING, _(PENDING)),
        (OPENED, _(OPENED)),
        (CLOSED, _(CLOSED)),
        (BLOQUED, _(BLOQUED)),
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=PENDING)

    objects = AccountManager.from_queryset(AccountQuerySet)()

    class Meta:
        unique_together = ('name', 'type')


class Transaction(BaseModel):
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    date = models.DateField()
    chart_of_account_detail = models.ForeignKey(
        ChartOfAccountDetail, on_delete=models.PROTECT, related_name='transactions', null=True, blank=True)

    PENDING, SCHEDULED, COMPLETED, CANCELED = 'Pending', 'Scheduled', 'Completed', 'Canceled'
    TRANSACTION_STATUS_CHOICES = (
        (PENDING, _(PENDING)),
        (SCHEDULED, _(SCHEDULED)),
        (COMPLETED, _(COMPLETED)),
        (CANCELED, _(CANCELED)),
    )
    status = models.CharField(
        max_length=20, choices=TRANSACTION_STATUS_CHOICES, default=PENDING)

    CREDIT, DEBIT = 'Credit', 'Debit'
    TRANSACTION_TYPE_CHOICES = (
        (CREDIT, _(CREDIT)),
        (DEBIT, _(DEBIT)),
    )
    type = models.CharField(
        max_length=20, choices=TRANSACTION_TYPE_CHOICES, default=CREDIT)
    # tags =

    objects = TransactionManager.from_queryset(TransactionQuerySet)()

    def __str__(self):
        return str(self.amount)


class Transfer(BaseModel):
    from_transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name='from_transaction')
    to_transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name='to_transaction')

    def __str__(self):
        return str(self.from_transaction) + ' to ' + str(self.to_transaction)
