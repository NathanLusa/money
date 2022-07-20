import requests
from datetime import datetime

from bs4 import BeautifulSoup
from utils import is_valid_date


class BaseDocument():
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
            try:
                return datetime.strptime(date_str, '%d/%m/%Y')
            except:
                try:
                    return datetime.strptime(date_str, '%d/%m/%Y %H:%M')
                except:
                    return None
        return None

    def get_soup(self):
        return BeautifulSoup(self.__get_content(), 'html.parser')

    def get_document_list(self):
        document_list = []

        table = self.get_soup().find('table')
        if table:
            tbody = table.find('tbody')
            if tbody:
                tr_list = tbody.find_all('tr')

        for tr in tr_list:
            td_list = tr.findAll('td')
            document_list.append({
                'date': self.get_date(td_list),
                'description': self.get_description(td_list),
                'url': self.get_url(td_list),
            })
        return document_list


class StockDocument(BaseDocument):
    def __init__(self, stock):
        super().__init__(stock)
        self.endpoint = 'https://www.fundamentus.com.br/fatos_relevantes.php'

    def get_date(self, td_list):
        return self.get_formated_date_or_none(td_list[0].text.strip())

    def get_description(self, td_list):
        return td_list[2].text.strip()

    def get_url(self, td_list):
        return td_list[3].a['href']


class FiiDocument(BaseDocument):
    def __init__(self, stock):
        super().__init__(stock)
        self.endpoint = 'https://www.fundamentus.com.br/fii_fatos_relevantes.php'

    def get_date(self, td_list):
        return self.get_formated_date_or_none(td_list[0].text.strip())

    def get_description(self, td_list):
        return td_list[1].text.strip()

    def get_url(self, td_list):
        return td_list[2].a['href']


def get_document_list(stock, stock_type):
    document_class = None
    match stock_type:
        case 'STOCK':
            document_class = StockDocument(stock)
        case 'FII':
            document_class = FiiDocument(stock)
        case _:
            return []
            # raise NotImplemented

    return document_class.get_document_list()
