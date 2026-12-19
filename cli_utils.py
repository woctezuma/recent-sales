import argparse
import datetime

DATE_FORMAT = "%Y%m%d"


def non_negative_int(value):
    parsed_value = int(value)
    if parsed_value < 0:
        raise argparse.ArgumentTypeError("must be greater than or equal to zero")
    return parsed_value


def date_string(value):
    try:
        datetime.datetime.strptime(value, DATE_FORMAT)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a date in YYYYMMDD format") from None
    return value
