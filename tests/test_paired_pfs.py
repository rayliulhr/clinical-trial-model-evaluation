import io
import unittest
from pathlib import Path

from paired_pfs import compare, read_cohort


class PairedPFSTests(unittest.TestCase):
    def test_hand_calculation_and_equal_comparator(self):
        with (Path(__file__).resolve().parents[1] / "examples/fictional_pfs.csv").open() as stream:
            result = compare(read_cohort(stream), 183)
        self.assertEqual(result["paired"], 4)
        self.assertAlmostEqual(result["brier_a"], (.16 + .09 + .04) / 3)
        self.assertAlmostEqual(result["brier_b"], .25)
        self.assertAlmostEqual(result["difference_a_minus_b"], result["brier_a"] - .25)

    def test_tied_event_then_censor_at_horizon(self):
        rows = [(10, 1, .5, .5), (10, 0, .5, .5), (20, 0, .5, .5)]
        result = compare(rows, 10)
        self.assertEqual(result["censoring_survival_at_horizon"], .5)
        self.assertAlmostEqual(result["brier_a"], .25)
        self.assertEqual(result["difference_a_minus_b"], 0)

    def test_missing_predictions_keep_roster_denominator(self):
        result = compare([(20, 1, 0, 0), (20, 1, None, .3)], 10)
        self.assertEqual(result["status"], "paired subset only")
        self.assertEqual((result["eligible"], result["score_a_available"], result["score_b_available"]), (2, 1, 2))
        self.assertEqual(compare([(1, 1, None, .2)], 10)["status"], "no common predictions")

    def test_support_and_all_events(self):
        self.assertNotIn("brier_a", compare([(10, 0, 0, 1)], 10))
        self.assertEqual(compare([(10, 1, .5, .5)], 10)["brier_a"], .25)

    def test_last_event_after_earlier_censor(self):
        result = compare([(1, 0, .2, .5), (5, 1, .7, .5)], 5)
        self.assertEqual(result["followed_past_horizon"], 0)
        self.assertAlmostEqual(result["censoring_survival_at_horizon"], .5)
        self.assertAlmostEqual(result["brier_a"], .09)
        self.assertAlmostEqual(result["brier_b"], .25)

    def test_invalid_inputs(self):
        head = "patient_id,followup_days,pfs_event,risk_a,risk_b\n"
        for content in ("a,1,1,0,1\na,2,1,0,1", "a,-1,1,0,1", "a,1,1,nan,0", "a,1,1,1",
                        "a,1,2,1,0", "a,1,1,1.5,0", "a,inf,0,1,0", ""):
            with self.subTest(content=content), self.assertRaises(ValueError):
                read_cohort(io.StringIO(head + content))
        with self.assertRaises(ValueError):
            compare([(1, 1, .2, .3)], float("nan"))
