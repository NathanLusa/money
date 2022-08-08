from django.db import models


class BaseManager(models.Manager):
    pass


class WalletManager(BaseManager):
    pass


class WalletStockManager(BaseManager):
    pass
