import datetime
import pathlib
import time

import steamspypi


def get_data_path(data_dir="data"):
    data_path = pathlib.Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    return data_path


def get_json_filename_suffixe():
    return "_steamspy.json"


def get_current_data(date_format="%Y%m%d", data_dir="data", current_date=None):
    current_date = current_date or time.strftime(date_format)
    json_filename = current_date + get_json_filename_suffixe()
    data_filename = get_data_path(data_dir) / json_filename
    data = steamspypi.load(str(data_filename))

    num_games = len(data.keys())
    print("[today] #games = %d" % num_games)

    return data


def get_date_days_ago(days, date_format="%Y%m%d", current_date=None):
    current_date = current_date or time.strftime(date_format)
    today = datetime.datetime.strptime(current_date, date_format)
    date_days_ago = today - datetime.timedelta(days)
    return date_days_ago.strftime(date_format)


def get_previous_data(
        date_format="%Y%m%d",
        previous_date=None,
        data_dir="data",
        current_date=None,
):
    current_date = current_date or time.strftime(date_format)
    if previous_date is None:
        previous_date = get_date_days_ago(48, date_format, current_date)

    previous_json_filename = previous_date + get_json_filename_suffixe()
    data_filename = get_data_path(data_dir) / previous_json_filename
    previous_data = steamspypi.load(str(data_filename))

    num_games = len(previous_data.keys())
    print("[previously] #games = %d" % num_games)

    a = datetime.datetime.strptime(previous_date, date_format)
    b = datetime.datetime.strptime(current_date, date_format)
    delta = b - a
    print("[previously] #days = %d" % delta.days)

    return previous_data, delta


def get_new_releases(data, previous_data, verbose=False):
    added_appids = set(data.keys()) - set(previous_data.keys())
    added_data = {appid: data[appid] for appid in added_appids}

    if verbose:
        print(added_data)

    num_games = len(added_data.keys())
    print("[new releases] #games = %d" % num_games)

    return added_data
