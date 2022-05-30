from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _

from localflavor.br.models import BRCNPJField

from core.models import BaseModel
from financial.models import Account


class Stock(BaseModel):
    account = models.ForeignKey(
        Account, on_delete=models.CASCADE, related_name='stocks')
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=6)
    cnpj = BRCNPJField(null=True, blank=True)

    STOCK, FII, ETF, BDR, FIAGRO = 'STOCK', 'FII', 'ETF', 'BDR', 'FIAGRO'
    STOCK_TYPE = (
        (STOCK, _('Stock')),
        (FII, _('FII')),
        (ETF, _('ETF')),
        (BDR, _('BDR')),
        (FIAGRO, _('FIAgro')),
    )
    type = models.CharField(max_length=10, choices=STOCK_TYPE, default=STOCK)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower('symbol'),
                'account',
                name="%(app_label)s_%(class)s_unique")
        ]

    def __str__(self):
        return f'{self.symbol} - {self.name}'


class StockPrice(BaseModel):
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='prices')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()

    class Meta:
        unique_together = ('stock', 'date')

    def __str__(self):
        return f'{self.stock.name} {self.date}'


class StockTransaction(BaseModel):
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='transactions')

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

    def __str__(self):
        return f'{self.stock.name} {self.date}'


class Wallet(BaseModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class WalletTransaction(BaseModel):
    wallet = models.ForeignKey(
        Wallet, on_delete=models.CASCADE, related_name='transactions')
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='wallet_transactions')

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

    def __str__(self):
        return f'{self.wallet.name} - {self.stock.name}'
