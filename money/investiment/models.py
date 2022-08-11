from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _

from localflavor.br.models import BRCNPJField

from core.models import BaseModel
from financial.models import Account, Transaction
from .managers import StockPriceManager, WalletManager, WalletDividendManager, WalletStockManager, WalletTransactionManager
from .querysets import StockPriceQuerySet, WalletQuerySet, WalletDividendQuerySet, WalletStockQuerySet, WalletTransactionQuerySet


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

    objects = StockPriceManager.from_queryset(StockPriceQuerySet)()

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
    effective_value = models.DecimalField(max_digits=12, decimal_places=8)

    DIVIDEND, JCP, YIELD = 'DIVIDEND', 'JCP', 'YIELD'
    DIVIDEND_TYPE = (
        (DIVIDEND, _('Dividend')),
        (JCP, _('JCP')),
        (YIELD, _('Yield')),
    )
    type = models.CharField(max_length=10, choices=DIVIDEND_TYPE,
                            default=DIVIDEND, blank=False, null=False)

    class Meta:
        unique_together = ('stock', 'ex_date', 'pay_date', 'value', 'type')

    def __str__(self):
        return f'{self.stock.name} {self.ex_date}'


class StockInfo(BaseModel):
    stock = models.OneToOneField(
        Stock, on_delete=models.CASCADE, related_name='info')
    market_cap = models.DecimalField(
        max_digits=12, decimal_places=2, default=0)
    # sector = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f'{self.stock.name}'


class StockDocument(BaseModel):
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='documents')
    date = models.DateField()
    description = models.CharField(max_length=100, blank=True, null=True)
    url = models.URLField()

    def __str__(self):
        return f'{self.date} - {self.description}'


class Wallet(BaseModel):
    name = models.CharField(max_length=100)

    objects = WalletManager.from_queryset(WalletQuerySet)()

    def __str__(self):
        return self.name


class WalletProjection(BaseModel):
    wallet = models.ForeignKey(
        Wallet, on_delete=models.CASCADE, related_name='XXX')
    stock_type = models.CharField(
        max_length=10, choices=Stock.STOCK_TYPE, default=Stock.STOCK, blank=False, null=False)
    percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)


class WalletStock(BaseModel):
    wallet = models.ForeignKey(
        Wallet, on_delete=models.CASCADE, related_name='stocks')
    stock = models.ForeignKey(
        Stock, on_delete=models.CASCADE, related_name='wallets')
    percent_projection = models.DecimalField(
        max_digits=5, decimal_places=2, default=0)

    objects = WalletStockManager.from_queryset(WalletStockQuerySet)()

    class Meta:
        unique_together = ('wallet', 'stock',)


class WalletTransaction(BaseModel):
    wallet_stock = models.ForeignKey(
        WalletStock, on_delete=models.CASCADE, related_name='transactions')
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

    objects = WalletTransactionManager.from_queryset(
        WalletTransactionQuerySet)()

    def __str__(self):
        return f'{self.wallet_stock.wallet.name} - {self.wallet_stock.stock.name}'

    @property
    def transaction_price(self):
        return self.price + (self.taxes / self.quantity)


class WalletDividend(BaseModel):
    wallet_stock = models.ForeignKey(
        WalletStock, on_delete=models.CASCADE, related_name='dividends')
    # wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='dividends')
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE)
    dividend = models.ForeignKey(
        StockDividends, on_delete=models.CASCADE, related_name='wallets_dividends')

    objects = WalletDividendManager.from_queryset(WalletDividendQuerySet)()

    class Meta:
        unique_together = ('wallet_stock', 'dividend',)
