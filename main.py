import argparse
import datetime

from snapshots import (
    get_current_data,
    get_date_days_ago,
    get_new_releases,
    get_previous_data,
)
from visualization import (
    FEATURE_TITLES,
    display_sales,
    get_display_parameters,
    prepare_display,
)

DEFAULT_TIME_WINDOW_IN_DAYS = 48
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


def build_argument_parser():
    parser = argparse.ArgumentParser(
        description="Visualize distributions of recently released Steam games.",
    )
    parser.add_argument(
        "--window-days",
        type=non_negative_int,
        default=DEFAULT_TIME_WINDOW_IN_DAYS,
        metavar="N",
        help="only include games added during the past N days; use 0 for the whole catalog (default: 48)",
    )
    parser.add_argument(
        "--feature",
        dest="feature_title",
        choices=FEATURE_TITLES,
        default="Revenue",
        help="feature to visualize (default: Revenue)",
    )
    parser.add_argument(
        "--output",
        help="save the histogram to this path instead of displaying it",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="directory containing SteamSpy snapshots (default: data)",
    )
    parser.add_argument(
        "--date",
        dest="current_date",
        type=date_string,
        help="current snapshot date in YYYYMMDD format (default: today)",
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="use a non-interactive matplotlib backend",
    )
    return parser


def main(
        no_display_available=False,
        time_window_in_days=DEFAULT_TIME_WINDOW_IN_DAYS,
        feature_title="Revenue",
        output_path=None,
        data_dir="data",
        current_date=None,
):
    if time_window_in_days < 0:
        raise ValueError("time_window_in_days must be greater than or equal to zero")

    data = get_current_data(data_dir=data_dir, current_date=current_date)

    if time_window_in_days > 0:
        previous_date = get_date_days_ago(time_window_in_days, current_date=current_date)
        previous_data, delta = get_previous_data(
            previous_date=previous_date,
            data_dir=data_dir,
            current_date=current_date,
        )
        database = get_new_releases(data, previous_data)
        title_suffixe = " released in the past " + str(delta.days) + " days"
    else:
        database = data
        title_suffixe = ""

    dict_parameters = get_display_parameters(feature_title=feature_title)
    x = prepare_display(database, dict_parameters)
    display_sales(
        x,
        dict_parameters,
        title_suffixe,
        no_display_available,
        output_path,
    )

    return True


def cli(argv=None):
    args = build_argument_parser().parse_args(argv)
    main(
        no_display_available=args.no_display,
        time_window_in_days=args.window_days,
        feature_title=args.feature_title,
        output_path=args.output,
        data_dir=args.data_dir,
        current_date=args.current_date,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
