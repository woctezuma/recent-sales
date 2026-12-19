import datetime
import json
import os
import shutil
import tempfile
import unittest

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
