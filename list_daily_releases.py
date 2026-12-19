import datetime

from release_analysis import (
    compute_revenue_dictionary,
    create_appid_late_dictionary,
    filter_dictionary,
    find_later_day,
    reverse_dictionary,
)
from release_reporting import display_ranking
from snapshots import (
    create_appid_dictionary,
    get_mid_of_interval,
    list_files,
    load_json_data,
)

__all__ = [
    "compute_revenue_dictionary",
    "create_appid_dictionary",
    "create_appid_late_dictionary",
    "display_ranking",
    "filter_dictionary",
    "find_later_day",
    "get_mid_of_interval",
    "list_files",
    "load_json_data",
    "main",
    "reverse_dictionary",
]


def main(chosen_date=None):
    date_format = "%Y%m%d"
    if chosen_date is None:
        chosen_date = datetime.datetime.now().strftime(date_format)

    dict_filename = "dict_appid.txt"
    D = create_appid_dictionary(dict_filename)
    time_window_duration = 90
    delta_in_days = 7

    date_days_ago = datetime.datetime.strptime(
        chosen_date,
        date_format,
    ) - datetime.timedelta(time_window_duration + delta_in_days)

    hard_date_threshold = datetime.datetime.strptime(
        "20170914",
        date_format,
    )
    check_delta = hard_date_threshold - date_days_ago
    if check_delta.days > 0:
        date_days_ago = hard_date_threshold
    date_days_ago_str = date_days_ago.strftime(date_format)

    D = filter_dictionary(D, date_days_ago_str, chosen_date)
    late_D = create_appid_late_dictionary(D, delta_in_days)
    revenue_D = compute_revenue_dictionary(D, late_D, remove_F2P=True)
    display_ranking(revenue_D, delta_in_days, num_ranks_to_show=50)

    return True


if __name__ == "__main__":
    main()
