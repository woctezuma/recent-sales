import datetime

from snapshots import load_json_data


def filter_dictionary(D, start_date_str, end_date_str, date_format="%Y%m%d"):
    start_date = datetime.datetime.strptime(start_date_str, date_format)
    end_date = datetime.datetime.strptime(end_date_str, date_format)
    filtered_D = {}

    for appID in D:
        date_str = D[appID][0]
        date = datetime.datetime.strptime(date_str, date_format)
        delta_start = date - start_date
        delta_end = end_date - date
        if (delta_start.days >= 0) and (delta_end.days >= 0):
            filtered_D[appID] = D[appID]

    return filtered_D


def reverse_dictionary(D):
    reversed_D = {}
    encountered_game_names_so_far = []

    for appID in D:
        date_str = D[appID][0]
        game_name = D[appID][-1]

        if game_name not in encountered_game_names_so_far:
            encountered_game_names_so_far.append(game_name)
            try:
                reversed_D[date_str].append(appID)
            except KeyError:
                reversed_D[date_str] = [appID]
        else:
            print("Duplicate " + game_name + " removed.")

    return reversed_D


def find_later_day(current_day_str, delta_in_days, date_format="%Y%m%d"):
    current_day = datetime.datetime.strptime(current_day_str, date_format)
    later_day = current_day + datetime.timedelta(delta_in_days)
    return later_day.strftime(date_format)


def create_appid_late_dictionary(D, delta_in_days=7, data_path="data/"):
    reversed_D = reverse_dictionary(D)
    late_D = {}

    for day in reversed_D:
        late_day = find_later_day(day, delta_in_days)
        data = load_json_data(late_day, data_path)

        for appID in reversed_D[day]:
            try:
                num_owners = int(data[appID]["owners"])
                price_in_cents = int(data[appID]["price"])
            except KeyError:
                continue

            late_D[appID] = [late_day, num_owners, price_in_cents]

    return late_D


def compute_revenue_dictionary(D, late_D, remove_F2P=False):
    original_app_id = set(D.keys())
    late_app_id = set(late_D.keys())
    consistent_app_id = original_app_id.intersection(late_app_id)
    revenue_D = {}

    for appID in consistent_app_id:
        previous_num_owners = int(D[appID][1])
        new_num_owners = int(late_D[appID][1])
        num_units_sold = new_num_owners - previous_num_owners

        previous_price = int(D[appID][2])
        new_price = int(late_D[appID][2])
        average_price = (previous_price + new_price) / 2.0
        revenue = average_price * num_units_sold
        game_name = D[appID][-1]
        revenue_D[appID] = [num_units_sold, revenue, game_name]

    if remove_F2P:
        for appID in list(filter(lambda x: revenue_D[x][1] <= 0, revenue_D.keys())):
            revenue_D.pop(appID)

    return revenue_D
