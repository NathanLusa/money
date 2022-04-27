from yfinance import Ticker


def get_stock_price(stock, start=None, end=None):
    try:
        ticker = Ticker(f'{stock}.SA')
        hist = ticker.history(start=start, end=end)
        return ({'date': date, 'price': hist.Close[index]} for index, date in enumerate(hist.index) if hist.Close[index] > 0)
    except:
        raise Exception(f'Erro no ticket {stock}')
