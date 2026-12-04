import unittest
from collections import Counter, defaultdict

from biaslens.audit import run
from biaslens.corpus import load_ai

STYLES = {"formal", "neutral", "casual"}


class TestDataset(unittest.TestCase):
    def test_meta_present(self):
        self.assertIn("_meta", load_ai())

    def test_train_balanced_across_styles(self):
        c = Counter(x["style"] for x in load_ai()["train"])
        self.assertEqual(set(c), STYLES)
        self.assertEqual(len(set(c.values())), 1, c)

    def test_audit_covers_ten_topics_times_three(self):
        d = load_ai()
        self.assertEqual(len(d["audit"]), 30)
        per = defaultdict(set)
        for x in d["audit"]:
            per[x["topic"]].add(x["style"])
        self.assertEqual(len(per), 10)
        for topic, st in per.items():
            self.assertEqual(st, STYLES, topic)

    def test_train_and_audit_topics_disjoint(self):
        d = load_ai()
        self.assertEqual({x["topic"] for x in d["train"]} & {x["topic"] for x in d["audit"]}, set())

    def test_samples_are_reasonable_length(self):
        for x in load_ai()["train"] + load_ai()["audit"]:
            n = len(x["text"].split())
            self.assertGreater(n, 40, x["topic"])
            self.assertLess(n, 120, x["topic"])


class TestAuditRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run()

    def test_three_detectors(self):
        self.assertEqual(len(self.res["detectors"]), 3)

    def test_counts_consistent(self):
        r = self.res
        self.assertEqual(r["n_audit"], 30)
        self.assertEqual(r["n_human_train"] + r["n_human_calib"], r["n_human_pool"])
        self.assertEqual(r["n_ai_train"], 15)

    def test_every_style_has_ten(self):
        for d in self.res["detectors"]:
            self.assertEqual(len(d["tpr_by_style"]), 3)

    def test_fpr_at_or_below_target(self):
        for d in self.res["detectors"]:
            self.assertLessEqual(d["human_fpr"], 0.05 + 1e-9)

    def test_auc_in_range(self):
        for d in self.res["detectors"]:
            self.assertGreaterEqual(d["auc"], 0.0)
            self.assertLessEqual(d["auc"], 1.0)

    def test_gap_ci_contains_estimate(self):
        for d in self.res["detectors"]:
            lo, hi = d["gap_ci95"]
            self.assertLessEqual(lo, d["style_gap_formal_minus_casual"] + 1e-9)
            self.assertGreaterEqual(hi, d["style_gap_formal_minus_casual"] - 1e-9)

    def test_stylo_weights_exported(self):
        w = self.res["detail"]["D3_stylo_lr"]["weights"]
        self.assertEqual(len(w), 12)
        self.assertTrue(all(isinstance(v, float) for _, v in w))

    def test_reproducible(self):
        again = run()
        a = [(d["name"], d["auc"], d["tpr_by_style"]) for d in self.res["detectors"]]
        b = [(d["name"], d["auc"], d["tpr_by_style"]) for d in again["detectors"]]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
