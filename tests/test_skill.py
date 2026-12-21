import unittest

from biaslens.skill import CharUnigramBaseline, run


class TestSkillDiagnostic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run()

    def test_all_styles_present(self):
        self.assertEqual(set(self.res["by_style"]), {"formal", "neutral", "casual"})

    def test_skill_identity(self):
        for r in self.res["by_style"].values():
            expected = 1.0 - r["nll_d1_mean"] / r["nll_unigram_mean"]
            self.assertAlmostEqual(r["skill_d1"], expected, places=3)

    def test_medians_are_finite(self):
        for r in self.res["by_style"].values():
            self.assertGreater(r["nll_d1_median_char"], 0.0)
            self.assertGreater(r["nll_unigram_median_char"], 0.0)

    def test_gap_ci_contains_estimate(self):
        g = self.res["skill_gap_formal_minus_casual"]
        self.assertEqual(g["n_topics"], 10)
        self.assertLessEqual(g["ci95"][0], g["estimate"] + 1e-9)
        self.assertGreaterEqual(g["ci95"][1], g["estimate"] - 1e-9)

    def test_does_not_report_flag_rates(self):
        self.assertNotIn("tpr_by_style", self.res)
        self.assertEqual(len(self.res["per_topic"]), 30)

    def test_unigram_matches_manual_formula(self):
        import math
        train = ["the quick brown fox"]
        u = CharUnigramBaseline(alpha=0.1).fit(train)
        s = " " + train[0].lower() + " "
        V = len(set(s))
        expected = -sum(math.log((s.count(c) + 0.1) / (len(s) + 0.1 * V)) for c in s) / len(s)
        self.assertAlmostEqual(u.score(train[0]), expected, places=9)


if __name__ == "__main__":
    unittest.main()
