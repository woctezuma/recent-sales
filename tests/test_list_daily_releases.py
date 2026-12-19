import contextlib
import io
import os

import list_daily_releases
from tests.helpers import TempDataTestCase, date_str, make_game, write_snapshot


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
