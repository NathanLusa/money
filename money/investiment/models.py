from django.db import models
from django.db.models import Sum, Q
from django.db.models.functions import Lower, Coalesce
from django.utils.translation import gettext_lazy as _

from localflavor.br.models import BRCNPJField

from core.models import BaseModel
from financial.models import Account


class Stock(BaseModel):
    name = models.CharField(max_length=100, blank=False, null=False)
    symbol = models.CharField(max_length=6, blank=False, null=False)
    cnpj = BRCNPJField(null=True, blank=True)

    STOCK, FII, ETF, BDR, FIAGRO = 'STOCK', 'FII', 'ETF', 'BDR', 'FIAGRO'
    STOCK_TYPE = (
        (STOCK, _('Stock')),
        (FII, _('FII')),
        (ETF, _('ETF')),
        (BDR, _('BDR')),
        (FIAGRO, _('FIAgro')),
    )
    type = models.CharField(max_length=10, choices=STOCK_TYPE,
                            default=STOCK, blank=False, null=False)

    class Meta:
        constraints = [models.UniqueConstraint(
            Lower('symbol'), name="%(app_label)s_%(class)s_unique")]

    @property
    def has_info(self):
        return hasattr(self, 'info')

    def __str__(self):
        return f'{self.symbol} - {self.name}'

    def last_price(self):
        last = self.prices.order_by('-date').first()
        return last.price if last else 0


class StockPrice(BaseModel):
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='prices')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()

    class Meta:
        unique_together = ('stock', 'date')

    def __str__(self):
        return f'{self.stock.name} {self.date}'


class StockDividends(BaseModel):
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='dividends')
    ex_date = models.DateField()
    pay_date = models.DateField()
    value = models.DecimalField(max_digits=12, decimal_places=8)

    DIVIDEND, JCP, YIELD = 'DIVIDEND', 'JCP', 'YIELD'
    DIVIDEND_TYPE = (
        (DIVIDEND, _('Dividend')),
        (JCP, _('JCP')),
        (YIELD, _('Yield')),
    )
    type = models.CharField(max_length=10, choices=DIVIDEND_TYPE,
                            default=DIVIDEND, blank=False, null=False)

    class Meta:
        unique_together = ('stock', 'pay_date', 'type')

    def __str__(self):
        return f'{self.stock.name} {self.date}'


class StockInfo(BaseModel):
    stock = models.OneToOneField(
        Stock, on_delete=models.CASCADE, related_name='info')
    market_cap = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    # sector = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f'{self.stock.name}'


class Wallet(BaseModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class WalletTransaction(BaseModel):
    wallet = models.ForeignKey(
        Wallet, on_delete=models.CASCADE, related_name='transactions')
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='wallet_transactions')
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name='stocks')

    BUY, SELL = 'buy', 'sell'
    TRANSACTION_TYPE_CHOICES = (
        (BUY, _('Buy')),
        (SELL, _('Sell')),
    )
    transaction_type = models.CharField(
        max_length=4, choices=TRANSACTION_TYPE_CHOICES, default=BUY)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    date = models.DateField()
    taxes = models.DecimalField(max_digits=10, decimal_places=2)
    pm = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f'{self.wallet.name} - {self.stock.name}'

    @property
    def total_quantity(self):
        quantity_sell = Coalesce(Sum('quantity', filter=Q(
            transaction_type=WalletTransaction.SELL)), 0)
        quantity_buy = Coalesce(Sum('quantity', filter=Q(
            transaction_type=WalletTransaction.BUY)), 0)

        last_transaction = WalletTransaction.objects.filter(
            wallet=self.wallet,
            stock=self.stock,
            account=self.account,
            date__lte=self.date,
            # pk__lte=self.pk,
        ).aggregate(
            total_quantity=(quantity_buy - quantity_sell),
        )

        return last_transaction['total_quantity']

    @property
    def transaction_price(self):
        return self.price + (self.taxes / self.quantity)

    def save(self, *args, **kwargs):
        last_transaction = WalletTransaction.objects.filter(
            wallet=self.wallet,
            stock=self.stock,
            account=self.account,
            date__lte=self.date,
            # pk__lt=self.pk,
        ).order_by('-date').order_by('-pk')

        if self.pk:
            last_transaction = last_transaction.filter(pk__lt=self.pk)

        last_transaction = last_transaction.first()

        pm = (self.quantity * self.transaction_price) / \
            (self.total_quantity if self.total_quantity > 0 else self.quantity)

        if last_transaction:
            pm = last_transaction.pm
            if self.transaction_type == WalletTransaction.BUY:
                pm = ((last_transaction.pm * last_transaction.total_quantity) +
                      (self.quantity * self.transaction_price)) / (self.total_quantity + self.quantity)
            elif self.total_quantity == 0:
                pm = 0

        self.pm = pm
        super(WalletTransaction, self).save(*args, **kwargs)
