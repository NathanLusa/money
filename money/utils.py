from dateutil import parser


def is_valid_date(date):
    try:
        return bool(parser.parse(date))
    except ValueError:
        return False
