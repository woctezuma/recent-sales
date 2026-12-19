import ast
import datetime
import json
import pathlib
import time

import steamspypi


def get_data_path(data_dir="data"):
    data_path = pathlib.Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    return data_path


def get_json_filename_suffixe():
    return "_steamspy.json"


def load_json_data(json_filename, data_path="data/"):
    if not json_filename.endswith(".json"):
        json_filename += get_json_filename_suffixe()

    data_filename = pathlib.Path(data_path) / json_filename
    try:
        with data_filename.open(encoding="utf8") as in_json_file:
            data = json.load(in_json_file)
    except FileNotFoundError:
        print("File not found:\t" + str(data_filename))
        data = {}

    return data


def list_files(folder_path):
    return [f.parts[-1] for f in pathlib.Path(folder_path).glob("*.json")]


def get_mid_of_interval(interval_as_str):
    interval_as_str_formatted = [
        s.replace(",", "") for s in interval_as_str.split("..")
    ]
    lower_bound = float(interval_as_str_formatted[0])
    upper_bound = float(interval_as_str_formatted[1])
    return (lower_bound + upper_bound) / 2


def create_appid_dictionary(dict_filename, data_path="data/"):
    try:
        with open(dict_filename, encoding="utf8") as infile:
            lines = infile.readlines()
            D = ast.literal_eval(lines[1])
    except FileNotFoundError:
        sorted_files = sorted(list_files(data_path))
        D = {}
        encountered_app_id_so_far = []

        for data_filename in sorted_files:
            print(data_filename)
            release_day = data_filename.split("_")[0]
            data = load_json_data(data_filename, data_path)
            added_appids = set(data.keys()) - set(encountered_app_id_so_far)

            num_games = len(added_appids)
            print("#games = %d" % num_games)

            for appid in added_appids:
                encountered_app_id_so_far.append(appid)
                num_owners_value = data[appid]["owners"]
                try:
                    num_owners = float(num_owners_value)
                except ValueError:
                    num_owners = get_mid_of_interval(num_owners_value)

                try:
                    price_in_cents = int(data[appid]["price"])
                except TypeError:
                    print(data[appid]["name"] + " has no set price.")
                    continue

                game_name = data[appid]["name"]
                D[appid] = [release_day, num_owners, price_in_cents, game_name]

        leading_comment = (
            "# Dictionary with key=appid and "
            "value=list of release day, #owners, price in cents, game name"
        )
        with open(dict_filename, "w", encoding="utf8") as outfile:
            print(leading_comment, file=outfile)
            print(D, file=outfile)

    return D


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
