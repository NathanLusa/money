from django.contrib import admin

from .models import Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail

models = [Account, Transaction, Transfer, ChartOfAccount, ChartOfAccountDetail]
for model in models:
    admin.site.register(model)
