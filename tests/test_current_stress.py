import unittest
from dataclasses import replace
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from study_planner.schedule import Exam, plan_study


class CurrentStressTest(unittest.TestCase):
    def test_current_stress_changes_the_action_seven_days_before_exam(self):
        now = datetime(2027, 1, 4, 8, tzinfo=ZoneInfo("America/Vancouver"))
        exam = Exam(
            title="Stress comparison",
            date=date(2027, 1, 11),
            mastery="low",
            difficulties=("hard", "easy", "easy"),
        )
        window = (time(9), time(20))
        expected = {
            "low": ({"rest": 41.12, "light": 45.20, "focused": 46.40}, "focused"),
            "medium": ({"rest": 40.70, "light": 43.50, "focused": 43.00}, "light"),
            "high": ({"rest": 38.63, "light": 36.75, "focused": 32.25}, "rest"),
        }

        for stress, (expected_scores, expected_action) in expected.items():
            with self.subTest(stress=stress):
                (day,) = plan_study(
                    replace(exam, current_stress=stress), [now.date()], window, now
                )
                actual_scores = {
                    score.action: round(score.expected_utility, 2)
                    for score in day.scores
                }
                self.assertEqual(day.days_left, 7)
                self.assertEqual(day.feasible_actions, set(expected_scores))
                self.assertEqual(actual_scores, expected_scores)
                self.assertEqual(day.action, expected_action)
