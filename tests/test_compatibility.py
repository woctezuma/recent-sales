import unittest

import list_daily_releases
import release_analysis
import release_reporting
import snapshots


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
