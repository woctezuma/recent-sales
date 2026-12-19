import unittest

import main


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
