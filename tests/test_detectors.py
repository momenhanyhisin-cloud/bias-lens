import unittest

import numpy as np

from biaslens.detectors import (CharNgramDetector, BurstinessDetector, StyloLR,
                                auc, calibrate, decide)


class TestAUC(unittest.TestCase):
    def test_perfect_separation(self):
        self.assertEqual(auc(np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9])), 1.0)

    def test_all_ties_is_half(self):
        self.assertEqual(auc(np.array([0, 1, 0, 1]), np.array([0.5] * 4)), 0.5)

    def test_reversed(self):
        self.assertEqual(auc(np.array([0, 0, 1, 1]), np.array([0.9, 0.8, 0.2, 0.1])), 0.0)

    def test_single_class_returns_half(self):
        self.assertEqual(auc(np.array([1, 1, 1]), np.array([0.3, 0.6, 0.9])), 0.5)


HUMAN = [
    "The probability of an event is a number between zero and one that measures how likely it is.",
    "A random variable maps each outcome of an experiment to a real number in a measurable way.",
    "Conditional probability describes how the assessment of one event changes given another.",
    "The expected value of a random variable is its probability-weighted average over all outcomes.",
    "Independence means that knowing one event occurred does not change the probability of the other.",
]
AI = [
    "Urban planners increasingly rely on data driven models to forecast congestion across large networks.",
    "Food waste arises at every stage of the supply chain and carries substantial environmental costs.",
    "Renewable generation is intermittent, which places new demands on storage and grid flexibility.",
    "Language learners benefit most from large amounts of comprehensible input rather than explicit rules.",
]


class TestCharNgram(unittest.TestCase):
    def test_fits_and_scores(self):
        d = CharNgramDetector().fit(HUMAN)
        self.assertTrue(np.isfinite(d.score(HUMAN[0])))

    def test_human_text_scores_lower_than_gibberish(self):
        # score = negative mean log-likelihood, so lower means more human
        d = CharNgramDetector().fit(HUMAN)
        self.assertLess(d.score(HUMAN[1]), d.score("zzz qqq xxx"))

    def test_unfitted_raises(self):
        with self.assertRaises(RuntimeError):
            CharNgramDetector().score("anything")


class TestBurstiness(unittest.TestCase):
    def test_uniform_scores_higher(self):
        d = BurstinessDetector().fit(HUMAN)
        uniform = "A short one. Another short one. A third short one. And a fourth one."
        varied = ("One. " + "This sentence is considerably longer than the previous one. "
                  + "Tiny. " + "Here is yet another sentence of quite different length indeed.")
        self.assertGreater(d.score(uniform), d.score(varied))


class TestStyloLR(unittest.TestCase):
    def test_learns_separation(self):
        d = StyloLR(epochs=400).fit(HUMAN, AI)
        self.assertGreater(d.score(AI[0]), d.score(HUMAN[0]))

    def test_contributions_shape(self):
        d = StyloLR(epochs=200).fit(HUMAN, AI)
        c = d.contributions(AI[0], top=3)
        self.assertEqual(len(c), 3)
        self.assertTrue(all(isinstance(k, str) and isinstance(v, float) for k, v in c))

    def test_weights_length(self):
        d = StyloLR(epochs=100).fit(HUMAN, AI)
        self.assertEqual(len(d.w), 13)      # 12 features + bias


class TestCalibrate(unittest.TestCase):
    def test_hits_target_fpr(self):
        d = CharNgramDetector().fit(HUMAN)
        thr = calibrate(d, HUMAN, AI, target_fpr=0.05)
        fpr = sum(decide(d, thr, t) for t in HUMAN) / len(HUMAN)
        # with 5 calibration items the smallest achievable FPR is already 1/5
        self.assertLessEqual(fpr, max(0.05, 1 / len(HUMAN)) + 1e-9)

    def test_direction_is_plus_one_or_minus_one(self):
        d = CharNgramDetector().fit(HUMAN)
        thr = calibrate(d, HUMAN, AI, target_fpr=0.05)
        self.assertIn(thr.direction, (1.0, -1.0))

    def test_decision_respects_direction(self):
        d = CharNgramDetector().fit(HUMAN)
        thr = calibrate(d, HUMAN, AI, target_fpr=0.05)
        self.assertIsInstance(decide(d, thr, AI[0]), bool)


if __name__ == "__main__":
    unittest.main()
