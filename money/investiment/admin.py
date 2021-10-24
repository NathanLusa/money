from django.contrib import admin

from .models import Stock, StockPrice, StockTransaction

models = [Stock, StockPrice, StockTransaction]
for model in models:
    admin.site.register(model)
