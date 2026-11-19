"""
CyberRAT — Unit tests for the risk scoring engine (app/services/scoring.py)
Author: Syed Mubashir Ahmed Hashmi (20089221)

These tests check the framework formula itself, with no database or web server:
    Overall Score = (sum of C_i x W_i) / 89 x 10
"""
import random
import unittest

import tests  # noqa: F401  (sets the import path and safe settings)
from app.services.scoring import (
    CRITERION_WEIGHTS,
    MAX_WEIGHTED_SUM,
    compute_score,
    get_risk_level,
)

ALL_NO = {f"c{i}": 1 for i in range(1, 11)}
ALL_YES = {f"c{i}": 5 for i in range(1, 11)}

# Worked example used in the supervisor report and the thesis:
# C1, C2, C9 = Yes; C4, C6 = Partial; all others = No.
WORKED_EXAMPLE = {"c1": 5, "c2": 5, "c3": 1, "c4": 3, "c5": 1,
                  "c6": 3, "c7": 1, "c8": 1, "c9": 5, "c10": 1}


class TestWeights(unittest.TestCase):

    def test_ten_criteria(self):
        self.assertEqual(len(CRITERION_WEIGHTS), 10)

    def test_weights_add_up_to_89(self):
        self.assertEqual(MAX_WEIGHTED_SUM, 89)


class TestOverallScore(unittest.TestCase):

    def test_all_no_gives_zero_and_critical(self):
        result = compute_score(ALL_NO)
        self.assertEqual(result["overall_score"], 0.0)
        self.assertEqual(result["risk_level"], "Critical")

    def test_all_yes_gives_ten_and_low(self):
        result = compute_score(ALL_YES)
        self.assertEqual(result["overall_score"], 10.0)
        self.assertEqual(result["risk_level"], "Low")

    def test_worked_example(self):
        # 10 + 10 + 8 + (0.5 x 9) + (0.5 x 8) = 36.5  ->  36.5 / 89 x 10 = 4.10
        result = compute_score(WORKED_EXAMPLE)
        self.assertEqual(result["overall_score"], 4.1)
        self.assertEqual(result["risk_level"], "High")

    def test_answer_scale(self):
        # Answers 1-2 = No (0), 3 = Partial (0.5), 4-5 = Yes (1).
        # Only C1 (weight 10) changes, so the score moves by 0, 0.56 or 1.12.
        expected = {1: 0.0, 2: 0.0, 3: 0.56, 4: 1.12, 5: 1.12}
        for answer, score in expected.items():
            answers = dict(ALL_NO, c1=answer)
            with self.subTest(answer=answer):
                self.assertEqual(compute_score(answers)["overall_score"], score)

    def test_score_always_between_0_and_10(self):
        rng = random.Random(2026)
        for _ in range(500):
            answers = {f"c{i}": rng.randint(1, 5) for i in range(1, 11)}
            score = compute_score(answers)["overall_score"]
            self.assertGreaterEqual(score, 0.0)
            self.assertLessEqual(score, 10.0)


class TestRiskBands(unittest.TestCase):

    def test_band_edges(self):
        cases = [(0.0, "Critical"), (3.99, "Critical"), (4.0, "High"), (5.99, "High"),
                 (6.0, "Medium"), (7.99, "Medium"), (8.0, "Low"), (10.0, "Low")]
        for score, level in cases:
            with self.subTest(score=score):
                self.assertEqual(get_risk_level(score), level)


class TestNistDomains(unittest.TestCase):
   #  def test_all_no_gives_zero_for_every_domain(self):
   #      domains = compute_score(ALL_NO)["domain_scores"]
    def test_worked_example_domains(self):
        domains = compute_score(WORKED_EXAMPLE)["domain_scores"]
        self.assertEqual(domains["protect"], 5.2)
        self.assertEqual(domains["recover"], 5.26)
        self.assertEqual(domains["identify"], 0.0)
        self.assertEqual(domains["respond"], 0.0)

    def test_detect_comes_from_c8(self):
        # C8 options 1-3 = no detection, 4 = intrusion detection, 5 = 24/7 monitoring
        expected = {1: 0.0, 2: 0.0, 3: 0.0, 4: 5.0, 5: 10.0}
        for answer, detect in expected.items():
            with self.subTest(c8=answer):
                result = compute_score(dict(ALL_NO, c8=answer))
                self.assertEqual(result["domain_scores"]["detect"], detect)

    def test_detect_does_not_change_overall_score(self):
        # C8 answers 4 and 5 are both "Yes" for the weighted formula,
        # so the overall score must be the same even though Detect differs.
        four = compute_score(dict(WORKED_EXAMPLE, c8=4))
        five = compute_score(dict(WORKED_EXAMPLE, c8=5))
        self.assertEqual(four["overall_score"], five["overall_score"])
        self.assertNotEqual(four["domain_scores"]["detect"], five["domain_scores"]["detect"])


class TestRecommendations(unittest.TestCase):

    def test_every_gap_gets_a_recommendation(self):
        recs = compute_score(ALL_NO)["recommendations"]
        critical = [r for r in recs if r.startswith("[CRITICAL]")]
        self.assertEqual(len(critical), 10)

    def test_partial_answer_gives_improve(self):
        recs = compute_score(dict(ALL_YES, c4=3))["recommendations"]
        self.assertTrue(any(r.startswith("[IMPROVE]") for r in recs))
        self.assertFalse(any(r.startswith("[CRITICAL]") for r in recs))

    def test_detect_recommendation_when_no_monitoring(self):
        recs = compute_score(dict(ALL_YES, c8=4))["recommendations"]
        self.assertTrue(any("DETECT" in r for r in recs))

    def test_full_marks_gives_maintain_only(self):
        recs = compute_score(ALL_YES)["recommendations"]
        self.assertTrue(all(r.startswith("[MAINTAIN]") for r in recs))


if __name__ == "__main__":
    unittest.main()
