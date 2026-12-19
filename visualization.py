import copy
import pathlib

import numpy as np

from list_daily_releases import get_mid_of_interval


def convert_price(value):
    return float(value) / 100


def convert_to_float(value):
    return float(value)


def convert_players(value):
    return int(value)


def convert_to_hours(value):
    return float(value) / 60


def convert_to_years(value):
    return float(value) / 60 / 24 / 365.25


FEATURE_CONFIGURATIONS = {
    "Price": {
        "xtitle": "Price (in USD)",
        "feature_name": "price",
        "upper_bound": 70,
        "transform": convert_price,
        "bin_list": [0.5 + i for i in range(0, 70)],
        "major_tick_value": 10,
        "minor_tick_value": 5,
    },
    "Steam Score": {
        "xtitle": "Steam Score",
        "feature_name": "score_rank",
        "upper_bound": 100,
        "transform": convert_to_float,
        "bin_list": 20,
        "major_tick_value": 10,
        "minor_tick_value": 5,
    },
    "#players": {
        "xtitle": "#players",
        "feature_name": "players_forever",
        "upper_bound": 25000,
        "transform": convert_players,
        "bin_list": range(0, 25000, 1000),
        "major_tick_value": 5000,
        "minor_tick_value": 1000,
    },
    "Revenue": {
        "xtitle": "Revenue (in USD)",
        "feature_name": "owners",
        "upper_bound": 100000,
        "transform": convert_to_float,
        "bin_list": range(0, 100000, 1000),
        "major_tick_value": 5000,
        "minor_tick_value": 1000,
    },
    "Average playtime": {
        "xtitle": "Average playtime (in hours)",
        "feature_name": "average_forever",
        "upper_bound": 100,
        "transform": convert_to_hours,
        "bin_list": 100,
        "major_tick_value": 20,
        "minor_tick_value": 5,
    },
    "Cumulated playtime": {
        "xtitle": "Cumulated playtime (in years)",
        "feature_name": "average_forever",
        "upper_bound": 2000,
        "transform": convert_to_years,
        "bin_list": 20000,
        "major_tick_value": 500,
        "minor_tick_value": 100,
    },
}

FEATURE_TITLES = tuple(FEATURE_CONFIGURATIONS)


def parse_feature_value(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return get_mid_of_interval(value)


def prepare_display(database, dict_parameters):
    feature_title = dict_parameters["feature_title"]
    feature_name = dict_parameters["feature_name"]
    transform = dict_parameters["transform"]

    x = []
    dico = {}
    num_skipped = 0
    for appid in database:
        feature_value = database[appid][feature_name]
        try:
            feature_value = parse_feature_value(feature_value)
        except (AttributeError, IndexError, TypeError, ValueError):
            num_skipped += 1
            continue
        formatted_feature_value = transform(feature_value)
        if feature_title == "Revenue":
            try:
                formatted_feature_value *= float(database[appid]["price"]) / 100
            except (TypeError, ValueError):
                num_skipped += 1
                continue
        if feature_title == "Cumulated playtime":
            formatted_feature_value *= float(database[appid]["players_forever"])
            formatted_feature_value = int(formatted_feature_value)
        x.append(formatted_feature_value)
        dico[appid] = formatted_feature_value

    if num_skipped:
        print(f"Skipped {num_skipped} games with missing or invalid values.")

    print("\nRanking")
    sorted_appids = sorted(dico, key=lambda val: dico[val], reverse=True)
    counter = 1
    for k in sorted_appids[:10]:
        sentence = "{:3}. appID = {:7}\t" + feature_name + " ={:12.0f}\tname = {}"
        print(sentence.format(counter, k, dico[k], database[k]["name"]))
        counter += 1

    return x


def get_display_parameters(feature_title):
    try:
        dict_parameters = copy.deepcopy(FEATURE_CONFIGURATIONS[feature_title])
    except KeyError:
        raise NotImplementedError from None

    dict_parameters["feature_title"] = feature_title
    return dict_parameters


def display_sales(
        x,
        dict_parameters,
        title_suffixe,
        no_display_available=False,
        output_path=None,
):
    feature_title = dict_parameters["feature_title"]
    xtitle = dict_parameters["xtitle"]
    upper_bound = dict_parameters["upper_bound"]
    bin_list = dict_parameters["bin_list"]
    major_tick_value = dict_parameters["major_tick_value"]
    minor_tick_value = dict_parameters["minor_tick_value"]

    if no_display_available or output_path is not None:
        import matplotlib

        matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    n, _, _ = ax.hist(x, bin_list, density=True, facecolor="g", alpha=0.75)
    print(f"\nIntegral = {sum(n)}")

    plt.xlabel(xtitle)
    plt.ylabel("Probability")
    plt.title(feature_title + " histogram of games" + title_suffixe)
    try:
        plt.axis([0, upper_bound, 0, max(n) * 1.01])
    except ValueError:
        print(f"Upper bound = {upper_bound} ; n = {n}")

    major_ticks = np.arange(0, 1 + upper_bound, major_tick_value)
    minor_ticks = np.arange(0, 1 + upper_bound, minor_tick_value)
    ax.set_xticks(major_ticks)
    ax.set_xticks(minor_ticks, minor=True)
    plt.grid(which="minor", alpha=0.2)
    plt.grid(which="major", alpha=0.5)

    if output_path is None:
        plt.show()
    else:
        output_path = pathlib.Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, bbox_inches="tight")
        plt.close(fig)
