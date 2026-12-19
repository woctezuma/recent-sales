import contextlib
import io
import unittest

import list_daily_releases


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
