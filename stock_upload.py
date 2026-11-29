from ast import arg
import os
import requests
from datetime import datetime, timedelta
from decimal import Decimal
from dotenv import load_dotenv
from openpyxl import load_workbook
from optparse import OptionParser

from ofx_upload import get_ofx_list
from money.stock_price import get_stock_price


def get_env(name):
    value = os.getenv(name)
    if not value:
        raise SystemExit(f'Set {name} in .env')
    return value


def get_stock_account_name(stock):
    return get_env('FII_ACCOUNT' if stock['type'] == 'FII' else 'STOCK_ACCOUNT')


class BaseUpload():
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port


class StockUpload(BaseUpload):
    __list = []

    def __init__(self, ip, port):
        super().__init__(ip, port)

    def __get_json_price(self, price, date):
        return {
            "price": str(round(Decimal(price), 2)),
            "date": date.strftime("%Y-%m-%d"),
        }

    def __load_stocks(self):
        res = requests.get(f'http://{self.ip}:{self.port}/api/stocks/')
        self.__list = res.json()

    def __load_prices(self):
        for stock in self.__list:
            res = requests.get(
                f'http://{self.ip}:{self.port}/api/stocks/{stock["id"]}/prices/')
            if res.status_code == 200:
                stock['prices'] = res.json()

    def load(self):
        self.__load_stocks()
        self.__load_prices()

    def get_stock(self, stock_symbol):
        return next((stock for stock in self.__list if stock["symbol"] == stock_symbol), None)

    def has_price(self, stock, price, date):
        json = self.__get_json_price(price, date)
        if 'prices' in stock:
            for price in stock['prices']:
                if price['date'] == json['date']:
                    return True
        return False

    def upload_price(self, stock_symbol, price, date):
        stock = self.get_stock(stock_symbol)

        if stock and (not self.has_price(stock, price, date)):
            res = requests.post(
                f'http://{self.ip}:{self.port}/api/stocks/{stock["id"]}/prices/', json=self.__get_json_price(price, date))

            if res.status_code != 201:
                raise print(res.json())

    def add_stock(self, stock_symbol, stock_type):
        stock = self.get_stock(stock_symbol)
        if not stock:
            res = requests.post(f'http://{self.ip}:{self.port}/api/stocks/', json={
                "name": stock_symbol,
                "symbol": stock_symbol,
                "type": stock_type,
            })
            if res.status_code == 201:
                self.__list.append(res.json())
            else:
                print(res.status_code)
                print(res.json())


class WalletUpload(BaseUpload):
    __list = []

    def __init__(self, ip, port, stock_upload, account_upload):
        super().__init__(ip, port)
        self.stock_upload = stock_upload
        self.account_upload = account_upload

    def __get_json_transaction(self, wallet_stock, account, price, quantity, date, taxes):
        return {
            "wallet_stock": wallet_stock["id"],
            "account": account["id"],
            "transaction_type": "buy" if quantity > 0 else "sell",
            "price": str(round(Decimal(price), 2)),
            "quantity": abs(quantity),
            "date": date.strftime("%Y-%m-%d"),
            "taxes": str(round(Decimal(taxes), 2)),
        }

    def __load_wallets(self):
        res = requests.get(f'http://{self.ip}:{self.port}/api/wallets/')
        self.__list = res.json()

    def __load_wallets_stocks(self):
        for wallet in self.__list:
            res = requests.get(
                f'http://{self.ip}:{self.port}/api/wallets/{wallet["id"]}/stocks/')
            if res.status_code == 200:
                wallet['stocks'] = res.json()

    def __load_wallets_transactions(self):
        for wallet in self.__list:
            res = requests.get(
                f'http://{self.ip}:{self.port}/api/wallets/{wallet["id"]}/transactions/')
            if res.status_code == 200:
                wallet['transactions'] = res.json()

    def load(self):
        self.__load_wallets()
        self.__load_wallets_stocks()
        self.__load_wallets_transactions()

    def get_wallet(self, wallet_name):
        return next((wallet for wallet in self.__list if wallet["name"] == wallet_name), None)

    def get_or_add_wallet_stock(self, wallet_name, stock_symbol, percent_projection):
        wallet = self.get_wallet(wallet_name)
        if wallet:
            stock = self.stock_upload.get_stock(stock_symbol)
            for wallet_stock in wallet['stocks']:
                if wallet_stock['stock'] == stock["id"]:
                    return wallet_stock

            res = requests.post(
                f'http://{self.ip}:{self.port}/api/wallets/{wallet["id"]}/stocks/', json={"stock": stock["id"], "percent_projection": percent_projection})
            if res.status_code == 201:
                wallet_stock = res.json()
                wallet['stocks'].append(wallet_stock)
                return wallet_stock
            else:
                raise print(res.json())
        return None

    def has_transaction(self, wallet, stock, wallet_stock, price, quantity, date, taxes):
        account_name = get_stock_account_name(stock)
        account = self.account_upload.get_account(account_name)
        if account:
            json = self.__get_json_transaction(
                wallet_stock, account, price, quantity, date, taxes)
            if 'transactions' in wallet:
                for transaction in wallet['transactions']:
                    if transaction == json:
                        return True
        return False

    def upload_transaction(self, wallet_name, stock_symbol, price, quantity, date, taxes, percent_projection):
        wallet = self.get_wallet(wallet_name)
        stock = self.stock_upload.get_stock(stock_symbol)

        if stock:
            account_name = get_stock_account_name(stock)
            account = self.account_upload.get_account(account_name)
            wallet_stock = self.get_or_add_wallet_stock(
                wallet_name, stock_symbol, percent_projection)

        if wallet and wallet_stock and account and (not self.has_transaction(wallet, stock, wallet_stock, price, quantity, date, taxes)):
            res = requests.post(
                f'http://{self.ip}:{self.port}/api/wallets/{wallet["id"]}/transactions/', json=self.__get_json_transaction(wallet_stock, account, price, quantity, date, taxes))

            if res.status_code != 201:
                raise print(res.json())


class AccountUpload(BaseUpload):
    __list = []

    def __get_json_account_transaction(self, amount, description, date, type):
        return {
            "amount": str(round(Decimal(amount), 2)),
            "description": description,
            "date": date.strftime("%Y-%m-%d"),
            "chart_of_account_detail": None,
            "status": "Pending",
            "type": type,
        }

    def __get_json_account_transfer(self, account_origin, account_destination, amount, description, date):
        return {
            "account_origin": account_origin["id"],
            "account_destination": account_destination["id"],
            "amount": str(round(Decimal(amount), 2)),
            "description": description,
            "date": date.strftime("%Y-%m-%d"),
            "status": "Pending"
        }

    def __load_accounts(self):
        res = requests.get(f'http://{self.ip}:{self.port}/api/accounts/')
        self.__list = res.json()

    def __load_account_transactions(self):
        for account in self.__list:
            res = requests.get(
                f'http://{self.ip}:{self.port}/api/accounts/{account["id"]}/transactions/')
            if res.status_code == 200:
                account['transactions'] = res.json()

    def __load_account_transfers(self):
        for account in self.__list:
            res = requests.get(
                f'http://{self.ip}:{self.port}/api/accounts/{account["id"]}/transfers/')
            if res.status_code == 200:
                account['transfers'] = res.json()

    def load(self):
        self.__load_accounts()
        self.__load_account_transactions()
        self.__load_account_transfers()

    def get_account(self, account_name):
        return next((acc for acc in self.__list if acc["name"] == account_name), None)

    def has_account_transaction(self, account, amount, description, date, type):
        json = self.__get_json_account_transaction(
            amount, description, date, type)
        if 'transactions' in account:
            for transaction in account['transactions']:
                if transaction == json:
                    return True
        return False

    def has_account_transfer(self, account_origin, account_destination, amount, description, date):
        json = self.__get_json_account_transfer(
            account_origin, account_destination, amount, description, date)
        if 'transfers' in account_origin:
            for transfer in account_origin['transfers']:
                if transfer == json:
                    return True
        return False

    def upload_account_transaction(self, account_name, amount, description, date, type):
        account = self.get_account(account_name)
        if account and (not self.has_account_transaction(account, amount, description, date, type)):
            res = requests.post(
                f'http://{self.ip}:{self.port}/api/accounts/{account["id"]}/transactions/', json=self.__get_json_account_transaction(amount, description, date, type))

            if res.status_code != 201:
                raise print(res.json())

    def upload_account_transfer(self, account_origin_name, account_destination_name, amount, description, date):
        account_origin = self.get_account(account_origin_name)
        account_destination = self.get_account(account_destination_name)
        if account_destination and (not self.has_account_transfer(account_origin, account_destination, amount, description, date)):
            res = requests.post(
                f'http://{self.ip}:{self.port}/api/accounts/{account_origin["id"]}/transfers/', json=self.__get_json_account_transfer(account_origin, account_destination, amount, description, date))

            if res.status_code != 201:
                print(res.json())
                raise print(res.json())


class MoneyUpload(BaseUpload):

    def __init__(self, ip, port):
        super().__init__(ip, port)
        self.account_upload = AccountUpload(ip, port)
        self.account_upload.load()

        self.stock_upload = StockUpload(ip, port)
        self.stock_upload.load()

        self.wallet_upload = WalletUpload(
            ip, port, self.stock_upload, self.account_upload)
        self.wallet_upload.load()


def excel(path, money_upload):
    workbook = load_workbook(filename=path)
    carteira_sheet = workbook['Carteira']
    aux_sheet = workbook['Aux']

    stock_list = []
    for i in range(2, 23):
        percent_projection = round(carteira_sheet[f'J{i}'].value * 100, 2)
        stock_type = carteira_sheet[f'L{i}'].value if carteira_sheet[f'L{i}'].value != 'Ação' else 'STOCK'
        stock = {
            'symbol': carteira_sheet[f'B{i}'].value, 'type': stock_type, 'percent_projection': percent_projection}
        stock_list.append(stock)
        money_upload.stock_upload.add_stock(stock['symbol'], stock['type'])

    # Stocks Transactions/Prices
    for stock in stock_list:
        percent_projection = stock['percent_projection']
        stock = stock['symbol']

        # Upload transactions
        if stock in workbook.sheetnames:
            stock_sheet = workbook[stock]
            line = 2
            while True:
                if stock_sheet[f'D{line}'].value is None:
                    break

                date = stock_sheet[f'D{line}'].value
                qtd = stock_sheet[f'E{line}'].value
                price = stock_sheet[f'F{line}'].value
                taxes = stock_sheet[f'H{line}'].value

                money_upload.wallet_upload.upload_transaction(
                    get_env('WALLET_NAME'), stock, price, qtd, date, taxes, percent_projection)

                line += 1

        # Upload prices
        prices = get_stock_price(stock,
                                 start=datetime.today() - timedelta(days=1),
                                 end=datetime.today() - timedelta(days=1), )
        for price in prices:
            print(stock, price)
            money_upload.stock_upload.upload_price(
                stock, price['price'], price['date'])

    # Accounts Transactions
    for i in range(2, 27):
        account_1 = aux_sheet[f'J{i}'].value
        date = aux_sheet[f'K{i}'].value
        amount = aux_sheet[f'L{i}'].value
        account_2 = aux_sheet[f'M{i}'].value

        if amount < 0:
            account_1, account_2 = account_2, account_1

        money_upload.account_upload.upload_account_transfer(
            account_2, account_1, abs(amount), 'Transfer', date)


def ofx(path, money_upload):
    account_name = get_env('OFX_ACCOUNT')
    # The directory itself and its subdirectories
    path_list = sorted(os.path.join(root, '') for root, _, _ in os.walk(path))

    for path in path_list:
        ofx_list = get_ofx_list(path)
        for ofx in ofx_list:
            for transaction in ofx.account.statement.transactions:
                # if ('TRANSFERIDO' in transaction.memo.upper()) or ('TRANSFERÊNCIA' in transaction.memo.upper()):
                #     continue
                type = 'Credit' if transaction.amount > 0 else 'Debit'
                money_upload.account_upload.upload_account_transaction(account_name, abs(
                    transaction.amount), transaction.memo, transaction.date, type)


if __name__ == '__main__':
    load_dotenv()

    parser = OptionParser()
    parser.add_option('--ip', dest='ip')
    parser.add_option('--port', dest='port')
    parser.add_option('--file', dest='file', help='path to the .xlsx file')
    parser.add_option('--ofx-dir', dest='ofx_dir', help='directory with .ofx files')
    (options, args) = parser.parse_args()

    if not options.file:
        parser.error('--file is required')
    if options.ofx_dir and not os.path.isdir(options.ofx_dir):
        parser.error(f'directory not found: {options.ofx_dir}')

    # Fail before uploading anything if a setting is missing
    for name in ('WALLET_NAME', 'STOCK_ACCOUNT', 'FII_ACCOUNT'):
        get_env(name)
    if options.ofx_dir:
        get_env('OFX_ACCOUNT')

    ip = args[0] if len(args) > 0 else os.getenv('API_HOST', '127.0.0.1')
    port = args[1] if len(args) > 1 else os.getenv('APP_PORT', '8001')

    money_upload = MoneyUpload(ip, port)

    excel(options.file, money_upload)
    if options.ofx_dir:
        ofx(options.ofx_dir, money_upload)
