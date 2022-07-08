from .models import WalletTransaction


def recalc_pm(wallet, account, stock):
    print(wallet, account, stock)
    transactions = WalletTransaction.objects.filter(
        wallet_id=wallet,
        stock=stock,
        # account=account,
    ).order_by('date', 'pk')

    last_pm = 0
    total_quantity = 0
    for transaction in transactions:
        if transaction.transaction_type == WalletTransaction.BUY:
            last_total = last_pm * total_quantity
            total = transaction.transaction_price * transaction.quantity
            last_pm = (last_total + total) / \
                (total_quantity + transaction.quantity)
            # breakpoint()
            total_quantity += transaction.quantity
        elif total_quantity == transaction.quantity:
            last_pm = 0
            total_quantity = 0
        else:
            total_quantity -= transaction.quantity

        transaction.pm = last_pm
        WalletTransaction.save(transaction)
