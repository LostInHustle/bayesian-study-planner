import unittest
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from study_planner.model import get_weighted_mastery
from study_planner.schedule import Exam, plan_study


class ConceptMasteryTest(unittest.TestCase):
    def test_mastery_changes_the_action_seven_days_before_exam(self):
        now = datetime(2027, 1, 4, 8, tzinfo=ZoneInfo("America/Vancouver"))
        exam_date = date(2027, 1, 11)
        difficulties = ("hard", "hard", "easy")
        window = (time(9), time(20))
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
                mastery = get_weighted_mastery(ratings, difficulties)
                self.assertEqual(mastery, expected_mastery)

                exam = Exam(
                    title="Mastery comparison",
                    date=exam_date,
                    mastery=mastery,
                    difficulties=difficulties,
                    current_stress="medium",
                )
                (day,) = plan_study(exam, [now.date()], window, now)
                actual_scores = {
                    score.action: round(score.expected_utility, 2)
                    for score in day.scores
                }
                self.assertEqual(day.days_left, 7)
                self.assertEqual(day.feasible_actions, set(expected_scores))
                self.assertEqual(actual_scores, expected_scores)
                self.assertEqual(day.action, expected_action)

    def test_halfway_averages_round_to_the_higher_level(self):
        difficulties = ("hard", "easy", "easy")
        self.assertEqual(
            get_weighted_mastery(("low", "high", "low"), difficulties), "medium"
        )
        self.assertEqual(
            get_weighted_mastery(("high", "high", "low"), difficulties), "high"
        )
