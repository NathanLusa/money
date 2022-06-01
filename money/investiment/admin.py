from django.contrib import admin

from .models import Stock, StockPrice


models = [Stock, StockPrice]
for model in models:
    admin.site.register(model)
