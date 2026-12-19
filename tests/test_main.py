import os
from unittest import mock

import steamspypi

import main
from tests.helpers import (
    TempDataTestCase,
    date_str,
    make_game,
    read_local_snapshot,
    write_snapshot,
)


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
