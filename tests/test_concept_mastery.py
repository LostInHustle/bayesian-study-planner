import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest.mock import patch
from zoneinfo import ZoneInfo

from study_planner import __main__ as cli
from study_planner.model import get_weighted_mastery


class ConceptMasteryTest(unittest.TestCase):
    def capture_plan(self, now, *arguments):
        output = StringIO()
        with (
            patch.object(sys, "argv", ["study-planner", "plan", *arguments]),
            patch.object(cli, "datetime", wraps=datetime) as clock,
            redirect_stdout(output),
        ):
            clock.now.return_value = now
            cli.main()
        return output.getvalue()

    def test_mastery_changes_the_action_seven_days_before_exam(self):
        now = datetime(2027, 1, 4, 8, tzinfo=ZoneInfo("America/Vancouver"))
        scenario = (
            "--exam-date",
            "2027-01-11",
            "--difficulty",
            "hard",
            "hard",
            "easy",
            "--stress",
            "medium",
        )
        cases = (
            (
                ("low", "high", "high"),
                "medium",
                {"rest": 51.70, "light": 56.50, "focused": 65.00},
                "focused",
            ),
            (
                ("high", "high", "low"),
                "high",
                {"rest": 73.70, "light": 78.50, "focused": 77.00},
                "light",
            ),
        )

        for ratings, expected_mastery, expected_scores, expected_action in cases:
            with self.subTest(ratings=ratings):
                concept_plan = self.capture_plan(
                    now, *scenario, "--concept-mastery", *ratings
                )
                overall_plan = self.capture_plan(
                    now, *scenario, "--mastery", expected_mastery
                )
                ratings_line = f"Concept mastery = {', '.join(ratings)}\n"
                self.assertIn(ratings_line, concept_plan)
                self.assertIn(f"Mastery = {expected_mastery}\n", concept_plan)
                self.assertEqual(
                    concept_plan.replace(ratings_line, "", 1), overall_plan
                )

                scores = ", ".join(
                    f"{action} = {utility:.2f}"
                    for action, utility in expected_scores.items()
                )
                self.assertIn(
                    f"2027-01-04 (7 days left): {scores}. Action = {expected_action} ",
                    concept_plan,
                )

    def test_halfway_averages_round_to_the_higher_level(self):
        difficulties = ("hard", "easy", "easy")
        self.assertEqual(
            get_weighted_mastery(("low", "high", "low"), difficulties), "medium"
        )
        self.assertEqual(
            get_weighted_mastery(("high", "high", "low"), difficulties), "high"
        )
