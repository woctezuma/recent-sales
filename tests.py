import datetime
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

import steamspypi

import list_daily_releases
import main

DATE_FORMAT = "%Y%m%d"


def date_str(days_ago):
    date = datetime.datetime.now() - datetime.timedelta(days=days_ago)
    return date.strftime(DATE_FORMAT)


def make_game(name, owners, price):
    return {
        "name": name,
        "owners": owners,
        "price": price,
        "score_rank": "80",
        "players_forever": "1000",
        "average_forever": "3600",
    }


def write_snapshot(data_dir, date, games):
    filename = os.path.join(data_dir, date + "_steamspy.json")
    with open(filename, "w", encoding="utf8") as outfile:
        json.dump(games, outfile)


def read_local_snapshot(filename):
    # Stand-in for steamspypi.load(): read a local JSON file instead of downloading data
    if filename and os.path.exists(filename):
        with open(filename, encoding="utf8") as infile:
            return json.load(infile)
    return {}


class TestDisplayParameters(unittest.TestCase):
    def test_feature_parameters(self):
        expected_features = {
            "Price": {
                "feature_name": "price",
                "xtitle": "Price (in USD)",
                "upper_bound": 70,
                "bin_list": [0.5 + i for i in range(0, 70)],
                "major_tick_value": 10,
                "minor_tick_value": 5,
                "transform_input": 1000,
                "transform_expected": 10,
            },
            "Steam Score": {
                "feature_name": "score_rank",
                "xtitle": "Steam Score",
                "upper_bound": 100,
                "bin_list": 20,
                "major_tick_value": 10,
                "minor_tick_value": 5,
                "transform_input": "80",
                "transform_expected": 80,
            },
            "#players": {
                "feature_name": "players_forever",
                "xtitle": "#players",
                "upper_bound": 25000,
                "bin_list": range(0, 25000, 1000),
                "major_tick_value": 5000,
                "minor_tick_value": 1000,
                "transform_input": "1000",
                "transform_expected": 1000,
            },
            "Revenue": {
                "feature_name": "owners",
                "xtitle": "Revenue (in USD)",
                "upper_bound": 100000,
                "bin_list": range(0, 100000, 1000),
                "major_tick_value": 5000,
                "minor_tick_value": 1000,
                "transform_input": "150",
                "transform_expected": 150,
            },
            "Average playtime": {
                "feature_name": "average_forever",
                "xtitle": "Average playtime (in hours)",
                "upper_bound": 100,
                "bin_list": 100,
                "major_tick_value": 20,
                "minor_tick_value": 5,
                "transform_input": 3600,
                "transform_expected": 60,
            },
            "Cumulated playtime": {
                "feature_name": "average_forever",
                "xtitle": "Cumulated playtime (in years)",
                "upper_bound": 2000,
                "bin_list": 20000,
                "major_tick_value": 500,
                "minor_tick_value": 100,
                "transform_input": 3600,
                "transform_expected": 3600 / 60 / 24 / 365.25,
            },
        }
        parameter_names = (
            "feature_name",
            "xtitle",
            "upper_bound",
            "bin_list",
            "major_tick_value",
            "minor_tick_value",
        )

        self.assertEqual(tuple(expected_features), main.FEATURE_TITLES)
        for feature_title, expected in expected_features.items():
            with self.subTest(feature=feature_title):
                parameters = main.get_display_parameters(feature_title)
                self.assertEqual(parameters["feature_title"], feature_title)
                for name in parameter_names:
                    self.assertEqual(parameters[name], expected[name])
                self.assertAlmostEqual(
                    parameters["transform"](expected["transform_input"]),
                    expected["transform_expected"],
                )

    def test_parameters_are_independent(self):
        first = main.get_display_parameters("Price")
        first["feature_name"] = "changed"
        first["bin_list"].append(100)

        second = main.get_display_parameters("Price")
        self.assertEqual(second["feature_name"], "price")
        self.assertNotIn(100, second["bin_list"])

    def test_unknown_feature(self):
        with self.assertRaises(NotImplementedError):
            main.get_display_parameters("Unknown")


class TempDataTestCase(unittest.TestCase):
    def setUp(self):
        self.previous_dir = os.getcwd()
        self.temp_dir = tempfile.mkdtemp()
        os.chdir(self.temp_dir)
        self.data_dir = os.path.join(self.temp_dir, "data")
        os.mkdir(self.data_dir)

    def tearDown(self):
        os.chdir(self.previous_dir)
        shutil.rmtree(self.temp_dir, ignore_errors=True)


class TestListDailyReleasesMethods(TempDataTestCase):
    def test_main(self):
        day1 = date_str(10)
        day2 = date_str(3)
        write_snapshot(self.data_dir, day1, {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
        })
        write_snapshot(self.data_dir, day2, {
            "10": make_game("Alpha", 250, 1000),
            "20": make_game("Beta", 150, 500),
            "30": make_game("Gamma", "0..100", "2500"),
        })

        assert list_daily_releases.main()


class TestMainMethods(TempDataTestCase):
    def test_main(self):
        write_snapshot(self.data_dir, date_str(0), {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
            "30": make_game("Gamma", "1000..2000", "1999"),
        })
        write_snapshot(self.data_dir, date_str(48), {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
        })

        with mock.patch.object(steamspypi, "load", side_effect=read_local_snapshot):
            assert main.main(no_display_available=True)

    def test_cli_with_options(self):
        current_date = date_str(0)
        write_snapshot(self.data_dir, current_date, {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
            "30": make_game("Gamma", "1000..2000", "1999"),
            "40": make_game("Missing price", "0..100", None),
            "50": make_game("Invalid price", "0..100", ""),
        })
        write_snapshot(self.data_dir, date_str(7), {
            "10": make_game("Alpha", "100..200", "1000"),
        })
        output_path = os.path.join(self.temp_dir, "plots", "price.png")

        with mock.patch.object(steamspypi, "load", side_effect=read_local_snapshot):
            result = main.cli([
                "--data-dir", self.data_dir,
                "--date", current_date,
                "--window-days", "7",
                "--feature", "Price",
                "--output", output_path,
            ])

        self.assertEqual(result, 0)
        self.assertTrue(os.path.isfile(output_path))
        self.assertGreater(os.path.getsize(output_path), 0)

    def test_whole_catalog(self):
        current_date = date_str(0)
        write_snapshot(self.data_dir, current_date, {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
        })

        with mock.patch.object(steamspypi, "load", side_effect=read_local_snapshot), \
                mock.patch.object(main, "get_previous_data") as get_previous_data, \
                mock.patch.object(main, "prepare_display", return_value=[]) as prepare_display, \
                mock.patch.object(main, "display_sales"):
            assert main.main(
                data_dir=self.data_dir,
                current_date=current_date,
                time_window_in_days=0,
            )

        get_previous_data.assert_not_called()
        self.assertEqual(set(prepare_display.call_args.args[0]), {"10", "20"})


if __name__ == '__main__':
    unittest.main()
