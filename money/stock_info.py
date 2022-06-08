import os
import requests

from bs4 import BeautifulSoup


class StockInfoBase:
    def __init__(self, stock):
        self.stock = stock
        self.url = ''

    def __get_url(self):
        return self.url.format(self.stock)

    def __get_content_file_name(self):
        return 'tmp/{}.html'.format(self.stock)

    def __load_content(self):
        file_name = self.__get_content_file_name()
        if os.path.exists(file_name):
            with open(file_name, 'r') as f:
                return f.read()

    def __save_content(self, content):
        with open(self.__get_content_file_name(), 'w') as f:
            f.write(content)

    def __get_content(self):
        content = self.__load_content()
        if content:
            return content

        response = requests.get(self.__get_url())
        if response.status_code == 200:
            self.__save_content(response.text)
            return response.content

    def get_soup(self):
        return BeautifulSoup(self.__get_content(), 'html.parser')

    def get_info(self):
        raise NotImplementedError


class StockInfoFII(StockInfoBase):
    def __init__(self, stock):
        super().__init__(stock)
        self.url = 'https://statusinvest.com.br/fundos-imobiliarios/{}'

    def get_market_cap(self):
        soup = self.get_soup()
        item_list = soup.find_all('div', class_='info')
        for item in item_list:
            div_info = item.findAll('div')
            for div in div_info:
                if div.span and div.span.text.upper() == 'PATRIMÔNIO':
                    market_cap = div.findAll('span')[1].text.strip().split(
                        ' ')[1].replace('.', '').replace(',', '.')
                    return int(market_cap) / 100 if market_cap else 0

    def get_info(self):
        return {
            'market_cap': self.get_market_cap(),
        }


class StockInfoStock(StockInfoBase):
    def __init__(self, stock):
        super().__init__(stock)
        self.url = 'https://statusinvest.com.br/acoes/{}'

    def get_market_cap(self):
        soup = self.get_soup()
        item_list = soup.find_all('div', class_='info')
        for item in item_list:
            h3s = div_info = item.findAll('h3', class_='title')
            for h3 in h3s:
                if 'PATRIMÔNIO' in h3.text.upper():
                    strong = h3.parent.parent.find('strong', class_='value')
                    market_cap = strong.text.strip().replace('.', '').replace(',', '.')
                    return int(market_cap) / 100 if market_cap else 0

    def get_info(self):
        return {
            'market_cap': self.get_market_cap(),
        }


class StockInfoETF(StockInfoBase):
    def __init__(self, stock):
        super().__init__(stock)
        self.url = 'https://statusinvest.com.br/etfs/{}'

    def get_market_cap(self):
        soup = self.get_soup()
        item_list = soup.find_all('div', class_='info')
        for item in item_list:
            spans = item.findAll('span', class_='sub-value')
            for span in spans:
                if 'PATRIMÔNIO' in span.text.upper():
                    strong = span.parent.find('strong', class_='value')
                    market_cap = strong.text.strip().replace('.', '').replace(',', '.')
                    return int(market_cap) / 100 if market_cap else 0

    def get_info(self):
        return {
            'market_cap': self.get_market_cap(),
        }


class StockInfoBDR(StockInfoBase):
    def __init__(self, stock):
        super().__init__(stock)
        self.url = 'https://statusinvest.com.br/bdrs/{}'

    def get_info(self):
        # soup = self.get_soup()
        raise NotImplementedError


def get_info(stock, type):
    match type.upper():
        case 'STOCK':
            stock_class = StockInfoStock(stock)
        case 'FII':
            stock_class = StockInfoFII(stock)
        case 'ETF':
            stock_class = StockInfoETF(stock)
        case 'BDR':
            stock_class = StockInfoBDR(stock)
        case _:
            raise ValueError('Invalid type')

    return stock_class.get_info()


if __name__ == '__main__':
    stocks = [
        {'stock': 'PETR3', 'type': 'STOCK'},
        # {'stock': 'SNFF11', 'type': 'FII'},
        # {'stock': 'IVVB11', 'type': 'ETF'},
        # {'stock': 'CAON34', 'type': 'BDR'},
    ]

    for stock in stocks:
        print(stock['stock'], get_info(**stock))
