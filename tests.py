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


if __name__ == '__main__':
    unittest.main()
