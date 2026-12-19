import contextlib
import datetime
import io
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

import steamspypi

import list_daily_releases
import main
import release_analysis
import release_reporting
import snapshots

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


class TestSnapshotMethods(TempDataTestCase):
    def test_load_json_data_and_list_files(self):
        day = date_str(0)
        games = {"10": make_game("Alpha", "100..200", "1000")}
        write_snapshot(self.data_dir, day, games)

        self.assertEqual(list_daily_releases.load_json_data(day), games)
        self.assertEqual(
            list_daily_releases.list_files(self.data_dir),
            [day + "_steamspy.json"],
        )

        with contextlib.redirect_stdout(io.StringIO()) as output:
            missing = list_daily_releases.load_json_data(date_str(1))
        self.assertEqual(missing, {})
        self.assertIn("File not found:", output.getvalue())

    def test_create_appid_dictionary_with_custom_data_path(self):
        custom_dir = os.path.join(self.temp_dir, "custom")
        os.mkdir(custom_dir)
        day1 = date_str(10)
        day2 = date_str(3)
        write_snapshot(custom_dir, day1, {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
        })
        write_snapshot(custom_dir, day2, {
            "10": make_game("Alpha", 250, 1000),
            "30": make_game("Gamma", "0..100", "2500"),
        })
        dict_filename = os.path.join(self.temp_dir, "dict_appid.txt")

        D = list_daily_releases.create_appid_dictionary(dict_filename, custom_dir)

        self.assertEqual(D["10"], [day1, 150, 1000, "Alpha"])
        self.assertEqual(D["20"], [day1, 50, 500, "Beta"])
        self.assertEqual(D["30"], [day2, 50, 2500, "Gamma"])
        with mock.patch.object(snapshots, "load_json_data") as load_json_data:
            cached = list_daily_releases.create_appid_dictionary(dict_filename, custom_dir)
        load_json_data.assert_not_called()
        self.assertEqual(cached, D)


class TestReleaseAnalysisMethods(unittest.TestCase):
    def test_filter_and_reverse_dictionary(self):
        D = {
            "10": ["20240101", 100, 1000, "Alpha"],
            "20": ["20240102", 50, 500, "Beta"],
            "30": ["20240103", 0, 0, "Alpha"],
            "40": ["20240201", 10, 2000, "Gamma"],
        }

        filtered = list_daily_releases.filter_dictionary(D, "20240102", "20240103")
        self.assertEqual(set(filtered), {"20", "30"})

        with contextlib.redirect_stdout(io.StringIO()) as output:
            reversed_D = list_daily_releases.reverse_dictionary(D)
        self.assertEqual(reversed_D["20240101"], ["10"])
        self.assertEqual(reversed_D["20240102"], ["20"])
        self.assertEqual(reversed_D["20240201"], ["40"])
        self.assertNotIn("20240103", reversed_D)
        self.assertIn("Duplicate Alpha removed.", output.getvalue())

    def test_late_snapshots_and_revenue(self):
        D = {
            "10": ["20240101", 100, 1000, "Alpha"],
            "20": ["20240101", 50, 500, "Beta"],
            "30": ["20240101", 10, 0, "Free"],
        }
        late_data = {
            "10": {"owners": 150, "price": 1200},
            "20": {"owners": 75, "price": 500},
            "30": {"owners": 20, "price": 0},
        }

        with mock.patch.object(release_analysis, "load_json_data", return_value=late_data) as load_json_data:
            late_D = list_daily_releases.create_appid_late_dictionary(D, 7, "custom")

        load_json_data.assert_called_once_with("20240108", "custom")
        self.assertEqual(late_D["10"], ["20240108", 150, 1200])
        revenue_D = list_daily_releases.compute_revenue_dictionary(D, late_D, remove_F2P=True)
        self.assertEqual(set(revenue_D), {"10", "20"})
        self.assertEqual(revenue_D["10"], [50, 55000, "Alpha"])
        self.assertEqual(revenue_D["20"], [25, 12500, "Beta"])


class TestReleaseReportingMethods(unittest.TestCase):
    def test_display_ranking(self):
        revenue_D = {
            "10": [50, 55000, "Alpha"],
            "20": [100, 12500, "Beta"],
        }
        with contextlib.redirect_stdout(io.StringIO()) as output:
            list_daily_releases.display_ranking(revenue_D, 7, num_ranks_to_show=1)

        sold_output, profitable_output = output.getvalue().split("\nMost profitable games")
        self.assertIn("Most sold units over the first 7 days", sold_output)
        self.assertIn("appID: 20", sold_output)
        self.assertNotIn("appID: 10", sold_output)
        self.assertIn("appID: 10", profitable_output)
        self.assertNotIn("appID: 20", profitable_output)


class TestCompatibilityImports(unittest.TestCase):
    def test_public_functions_are_reexported(self):
        for name in ("create_appid_dictionary", "get_mid_of_interval", "list_files", "load_json_data"):
            with self.subTest(module="snapshots", function=name):
                self.assertIs(getattr(list_daily_releases, name), getattr(snapshots, name))

        for name in (
                "compute_revenue_dictionary",
                "create_appid_late_dictionary",
                "filter_dictionary",
                "find_later_day",
                "reverse_dictionary",
        ):
            with self.subTest(module="release_analysis", function=name):
                self.assertIs(getattr(list_daily_releases, name), getattr(release_analysis, name))

        self.assertIs(list_daily_releases.display_ranking, release_reporting.display_ranking)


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

    def test_cli_with_options(self):
        custom_dir = os.path.join(self.temp_dir, "custom")
        cache_dir = os.path.join(self.temp_dir, "cache")
        os.mkdir(custom_dir)
        os.mkdir(cache_dir)
        write_snapshot(custom_dir, "20231201", {
            "40": make_game("Old", "0..100", "1000"),
        })
        write_snapshot(custom_dir, "20231215", {
            "40": make_game("Old", 200, 1000),
        })
        write_snapshot(custom_dir, "20240101", {
            "10": make_game("Alpha", "100..200", "1000"),
            "20": make_game("Beta", "0..100", "500"),
        })
        write_snapshot(custom_dir, "20240115", {
            "10": make_game("Alpha", 250, 1200),
            "20": make_game("Beta", 75, 500),
        })
        dict_filename = os.path.join(cache_dir, "custom_dict.txt")

        with contextlib.redirect_stdout(io.StringIO()) as output:
            result = list_daily_releases.cli([
                "--date", "20240120",
                "--window-days", "30",
                "--sales-lag", "14",
                "--data-dir", custom_dir,
                "--dict-filename", dict_filename,
                "--num-ranks", "1",
            ])

        self.assertEqual(result, 0)
        self.assertTrue(os.path.isfile(dict_filename))
        self.assertEqual(output.getvalue().count("appID:"), 2)
        self.assertIn("Alpha", output.getvalue())
        self.assertNotIn("Beta", output.getvalue())
        self.assertNotIn("Old", output.getvalue())

    def test_cli_rejects_invalid_arguments(self):
        invalid_arguments = (
            ["--window-days", "-1"],
            ["--sales-lag", "-1"],
            ["--num-ranks", "-1"],
            ["--date", "2024-01-01"],
        )
        for argv in invalid_arguments:
            with self.subTest(arguments=argv):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as raised:
                        list_daily_releases.cli(argv)
                self.assertEqual(raised.exception.code, 2)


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
