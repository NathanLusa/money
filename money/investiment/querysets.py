from django.apps import apps
from django.db.models import Prefetch, Sum, Q, FloatField, OuterRef, Subquery, F
from django.db.models.functions import Coalesce

from core.models import BaseQuerySet


class StockPriceQuerySet(BaseQuerySet):
    def _get_stock_price_model(self):
        return apps.get_model('investiment.StockPrice')

    def get_subquery_last_price(self, outref_stock_price, date_limit):
        return self.filter(
            stock=OuterRef(outref_stock_price),
            date__lte=date_limit
        ).order_by('-date')


class WalletQuerySet(BaseQuerySet):
    pass


class WalletStockQuerySet(BaseQuerySet):
    def prefetch_dividends(self, stock_id):
        wallet_dividend_model = apps.get_model('investiment.WalletDividend')
        dividends = wallet_dividend_model.objects.filter(
            wallet_stock__stock=stock_id).order_by('transaction__date')

        return self.prefetch_related(
            Prefetch('dividends', queryset=dividends,
                     to_attr='wallet_dividends'),
        )

    def prefetch_transactions(self, stock_id):
        wallet_transaction_model = apps.get_model(
            'investiment.WalletTransaction')
        transactions = wallet_transaction_model.objects.filter(
            wallet_stock__stock=stock_id).order_by('date')

        return self.prefetch_related(
            Prefetch('transactions', queryset=transactions,
                     to_attr='wallet_transactions'),
        )

    def add_last_price(self, subquery_last_price):
        return self.annotate(last_price=Subquery(subquery_last_price.values('price')[:1]))

    def add_pm(self, subquery_quantity):
        return self.annotate(quantity=Subquery(subquery_quantity.values('quantity')[:1]))

    def add_quantity(self, subquery_quantity):
        return self.annotate(pm=Subquery(subquery_quantity.values('pm')[:1]))

    def add_total_value(self):
        return self.annotate(total=F('last_price')*F('quantity'))


class WalletDividendQuerySet(BaseQuerySet):
    def get_subquery_yelds(self, outref_wallet, outref_stock, date_limit):
        return self.filter(
            wallet_stock__wallet=OuterRef(outref_wallet),
            wallet_stock__stock=OuterRef(outref_stock),
            dividend__stock=OuterRef(outref_stock),
            dividend__pay_date__lte=date_limit,
        ).add_dummy_group(
        ).annotate(
            total_yield=Sum('transaction__amount', output_field=FloatField()),
        ).values(
            'total_yield',
        )


class WalletTransactionQuerySet(BaseQuerySet):
    def _get_wallet_transaction_model(self):
        return apps.get_model('investiment.WalletTransaction')

    def add_total_buy(self):
        wallet_transaction_model = self._get_wallet_transaction_model()
        total_buy = Coalesce(
            (Sum('price', filter=Q(transaction_type=wallet_transaction_model.BUY), output_field=FloatField()) *
             Sum('quantity', filter=Q(transaction_type=wallet_transaction_model.BUY), output_field=FloatField())) +
            Sum('taxes', filter=Q(transaction_type=wallet_transaction_model.BUY), output_field=FloatField()), 0.00)

        return self.annotate(buy=total_buy)

    def add_total_sell(self):
        wallet_transaction_model = self._get_wallet_transaction_model()
        total_sell = Coalesce(
            (Sum('price', filter=Q(transaction_type=wallet_transaction_model.SELL), output_field=FloatField()) *
             Sum('quantity', filter=Q(transaction_type=wallet_transaction_model.SELL), output_field=FloatField())) +
            Sum('taxes', filter=Q(transaction_type=wallet_transaction_model.SELL), output_field=FloatField()), 0.00)

        return self.annotate(sell=total_sell)

    def add_aggregate_balance(self):
        return self.aggregate(balance=Coalesce(Sum('sell')-Sum('buy'), 0.0))

    def get_subquery_quantity_walletstock(self, outref_walletstock, date_limit):
        wallet_transaction_model = self._get_wallet_transaction_model()
        return self.filter(
            wallet_stock=OuterRef(outref_walletstock),
            date__lte=date_limit
        ).add_dummy_group(
        ).annotate(
            quantity=(
                Coalesce(Sum('quantity', filter=Q(transaction_type=wallet_transaction_model.BUY)), 0) -
                Coalesce(Sum('quantity', filter=Q(
                    transaction_type=wallet_transaction_model.SELL)), 0)
            ),
        )

    def get_subquery_quantity(self, outref_wallet, outref_stock, date_limit):
        wallet_transaction_model = self._get_wallet_transaction_model()
        return self.filter(
            wallet_stock__wallet=OuterRef(outref_wallet),
            wallet_stock__stock=OuterRef(outref_stock),
            date__lte=date_limit
        ).add_dummy_group(
        ).annotate(
            quantity=(
                Coalesce(Sum('quantity', filter=Q(transaction_type=wallet_transaction_model.BUY)), 0) -
                Coalesce(Sum('quantity', filter=Q(
                    transaction_type=wallet_transaction_model.SELL)), 0)
            ),
        )
