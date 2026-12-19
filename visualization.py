import pathlib

import numpy as np

from list_daily_releases import get_mid_of_interval

FEATURE_TITLES = (
    "Price",
    "Steam Score",
    "#players",
    "Revenue",
    "Average playtime",
    "Cumulated playtime",
)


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
    if feature_title == "Price":
        xtitle = feature_title + " (in USD)"
        feature_name = feature_title.lower()
        upper_bound = 70

        def transform(x):
            return float(x) / 100

        bin_list = [0.5 + i for i in range(0, upper_bound)]
        major_tick_value = 10
        minor_tick_value = 5
    elif feature_title == "Steam Score":
        xtitle = feature_title
        feature_name = "score_rank"
        upper_bound = 100

        def transform(x):
            return float(x)

        bin_list = 20
        major_tick_value = 10
        minor_tick_value = 5
    elif feature_title == "#players":
        xtitle = feature_title
        feature_name = "players_forever"
        upper_bound = 25000

        def transform(x):
            return int(x)

        bin_list = range(0, upper_bound, int(upper_bound / 25))
        major_tick_value = 5000
        minor_tick_value = 1000
    elif feature_title == "Revenue":
        xtitle = feature_title + " (in USD)"
        feature_name = "owners"
        upper_bound = 100000

        def transform(x):
            return float(x)

        bin_list = range(0, upper_bound, 1000)
        major_tick_value = 5000
        minor_tick_value = 1000
    elif feature_title == "Average playtime":
        xtitle = feature_title + " (in hours)"
        feature_name = "average_forever"
        upper_bound = 100

        def transform(x):
            return float(x) / 60

        bin_list = 100
        major_tick_value = 20
        minor_tick_value = 5
    elif feature_title == "Cumulated playtime":
        xtitle = feature_title + " (in years)"
        feature_name = "average_forever"
        upper_bound = 2000

        def transform(x):
            return float(x) / 60 / 24 / 365.25

        bin_list = 20000
        major_tick_value = 500
        minor_tick_value = 100
    else:
        raise NotImplementedError

    dict_parameters = {
        "feature_title": feature_title,
        "xtitle": xtitle,
        "feature_name": feature_name,
        "upper_bound": upper_bound,
        "transform": transform,
        "bin_list": bin_list,
        "major_tick_value": major_tick_value,
        "minor_tick_value": minor_tick_value,
    }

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
