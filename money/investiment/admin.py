from django.contrib import admin

from .models import Stock, StockPrice, StockTransaction


@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    fields = ('stock', 'price', 'quantity', 'date')
    list_display = ('stock', 'price', 'quantity', 'date')
    list_filter = ('stock', 'date')
    search_fields = ('stock', 'price', 'quantity', 'date')


models = [Stock, StockPrice]
for model in models:
    admin.site.register(model)
