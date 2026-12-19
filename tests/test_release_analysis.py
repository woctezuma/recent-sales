import contextlib
import io
import unittest
from unittest import mock

import list_daily_releases
import release_analysis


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
