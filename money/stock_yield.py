import requests
from datetime import datetime

from bs4 import BeautifulSoup
from utils import is_valid_date


class BaseYield():
    __headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'}

    def __init__(self, stock):
        self.stock = stock
        self.endpoint = ''

    def __get_content(self):
        response = requests.get(self.endpoint, params={
                                'papel': self.stock}, headers=self.__headers)
        if response.status_code == 200:
            return response.content

    def get_formated_date_or_none(self, date_str):
        if is_valid_date(date_str):
            return datetime.strptime(date_str, '%d/%m/%Y')
        return None

    def get_soup(self):
        return BeautifulSoup(self.__get_content(), 'html.parser')

    def get_yield_list(self):
        yield_list = []
        tr_list = []

        table = self.get_soup().find('table')
        if table:
            tbody = table.find('tbody')
            if tbody:
                tr_list = tbody.find_all('tr')

        for tr in tr_list:
            tds = tr.findAll('td')
            yield_type = self.get_yield_type(tds).upper()
            ir_factor = 1
            match yield_type:
                case 'RENDIMENTO':
                    yield_type = 'YIELD'
                case 'DIVIDENDO':
                    yield_type = 'DIVIDEND'
                case 'JUROS':
                    yield_type = 'JCP'
                    ir_factor = 0.85
                case 'JRS CAP PROPRIO':
                    yield_type = 'JCP'
                    ir_factor = 0.85
                case 'REST CAP DIN':
                    yield_type = 'JCP'
                    ir_factor = 0.85
                # case 'AMORTIZAÇÃO':
                #     yield_type = 'AMORTIZATION'
                case 'JRS CAP PRÓPRIO':
                    yield_type = 'JCP'
                    ir_factor = 0.85
                case _:
                    print(f'Stock: {self.stock}, Yield: {yield_type}')
                    yield_type = 'DIVIDEND'
                    # raise NotImplemented

            yield_list.append({
                'ex_date': self.get_ex_date(tds),
                'pay_date': self.get_pay_date(tds) or self.get_ex_date(tds),
                'value': float(self.get_value(tds).replace(',', '.')),
                'effective_value': float(self.get_value(tds).replace(',', '.')) * ir_factor,
                'type': yield_type,
            })
        return yield_list


class StockYield(BaseYield):
    def __init__(self, stock):
        super().__init__(stock)
        self.endpoint = 'https://www.fundamentus.com.br/proventos.php'

    def get_ex_date(self, td_list):
        return self.get_formated_date_or_none(td_list[0].text.strip())

    def get_pay_date(self, td_list):
        return self.get_formated_date_or_none(td_list[3].text.strip())

    def get_value(self, td_list):
        return td_list[1].text.strip()

    def get_yield_type(self, td_list):
        return td_list[2].text.strip()


class FiiYield(BaseYield):
    def __init__(self, stock):
        super().__init__(stock)
        self.endpoint = 'https://www.fundamentus.com.br/fii_proventos.php'

    def get_ex_date(self, td_list):
        return self.get_formated_date_or_none(td_list[0].text.strip())

    def get_pay_date(self, td_list):
        return self.get_formated_date_or_none(td_list[2].text.strip())

    def get_value(self, td_list):
        return td_list[3].text.strip()

    def get_yield_type(self, td_list):
        return td_list[1].text.strip()


def get_yield_list(stock, stock_type):
    yield_class = None
    match stock_type:
        case 'STOCK':
            yield_class = StockYield(stock)
        case 'FII':
            yield_class = FiiYield(stock)
        case _:
            return []
            # raise NotImplemented

    return yield_class.get_yield_list()
