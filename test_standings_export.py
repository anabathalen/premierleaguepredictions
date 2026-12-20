import unittest

import pandas as pd

from data_manager import GitHubDataManager


class FakeConfig:
    def get_users(self):
        return {
            "admin": {"display_name": "Administrator", "is_admin": True},
            "alice": {"display_name": "Alice"},
            "bob": {"display_name": "Bob"},
        }


class CumulativeStandingsTests(unittest.TestCase):
    def setUp(self):
        self.manager = GitHubDataManager.__new__(GitHubDataManager)
        self.manager.config = FakeConfig()

        results = {
            1: pd.DataFrame([{"home_score": 1, "away_score": 0}]),
            38: pd.DataFrame([{"home_score": 1, "away_score": 1}]),
        }
        predictions = {
            1: {
                "alice": {"predictions": [{"home_score": 1, "away_score": 0}]},
                "bob": {"predictions": [{"home_score": 0, "away_score": 1}]},
            },
            38: {
                "bob": {"predictions": [{"home_score": 1, "away_score": 1}]},
            },
        }

        self.manager.load_results = lambda week: results.get(week)
        self.manager.load_predictions = lambda week: predictions.get(week, {})
        self.manager.get_manual_adjustments = lambda: [
            {"username": "alice", "points_change": 1}
        ]

    def test_exports_all_weeks_without_prediction_fields(self):
        standings = self.manager.build_cumulative_standings(38)

        self.assertEqual(len(standings), 76)
        self.assertEqual(sorted(standings["Gameweek"].unique()), list(range(1, 39)))
        self.assertEqual(
            list(standings.columns),
            [
                "Gameweek",
                "Position",
                "Player",
                "Week_Points",
                "Cumulative_Points",
                "Manual_Adjustments",
                "Total_Points",
            ],
        )
        self.assertNotIn("Username", standings.columns)
        self.assertFalse(any("predict" in column.lower() for column in standings.columns))

    def test_uses_existing_scoring_and_missed_prediction_rule(self):
        standings = self.manager.build_cumulative_standings(38)
        final = standings[standings["Gameweek"] == 38].set_index("Player")

        self.assertEqual(final.loc["Alice", "Week_Points"], 2)
        self.assertEqual(final.loc["Alice", "Cumulative_Points"], 4)
        self.assertEqual(final.loc["Alice", "Manual_Adjustments"], 1)
        self.assertEqual(final.loc["Alice", "Total_Points"], 5)
        self.assertEqual(final.loc["Bob", "Total_Points"], 2)

    def test_rejects_invalid_week_ranges(self):
        for invalid_week in (0, 39, True, 3.5):
            with self.subTest(invalid_week=invalid_week):
                with self.assertRaises(ValueError):
                    self.manager.build_cumulative_standings(invalid_week)


if __name__ == "__main__":
    unittest.main()
