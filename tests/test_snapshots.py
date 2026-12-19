import contextlib
import io
import os
from unittest import mock

import list_daily_releases
import snapshots
from tests.helpers import TempDataTestCase, date_str, make_game, write_snapshot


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
