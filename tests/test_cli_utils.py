import argparse
import unittest

import cli_utils
import list_daily_releases
import main


class TestCliUtils(unittest.TestCase):
    def test_non_negative_int(self):
        self.assertEqual(cli_utils.non_negative_int("0"), 0)
        self.assertEqual(cli_utils.non_negative_int("12"), 12)
        with self.assertRaises(argparse.ArgumentTypeError):
            cli_utils.non_negative_int("-1")

    def test_date_string(self):
        self.assertEqual(cli_utils.date_string("20240229"), "20240229")
        with self.assertRaises(argparse.ArgumentTypeError):
            cli_utils.date_string("2023-02-29")

    def test_entry_points_share_validators(self):
        for module in (main, list_daily_releases):
            self.assertIs(module.non_negative_int, cli_utils.non_negative_int)
            self.assertIs(module.date_string, cli_utils.date_string)
            self.assertEqual(module.DATE_FORMAT, cli_utils.DATE_FORMAT)
