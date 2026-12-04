import unittest

from biaslens.text import sentences, tokenize, words
from biaslens.detectors import cv, mtld


class TestSentences(unittest.TestCase):
    def test_basic_split(self):
        s = sentences("One. Two! Three?")
        self.assertEqual(len(s), 3)

    def test_abbreviation_not_split(self):
        s = sentences("Dr. Smith teaches at the Univ. of York. He likes it.")
        self.assertEqual(len(s), 2, s)

    def test_decimal_not_split(self):
        s = sentences("The value is 3.14 in this case. That is close to pi.")
        self.assertEqual(len(s), 2, s)

    def test_empty(self):
        self.assertEqual(sentences(""), [])


class TestTokenize(unittest.TestCase):
    def test_lowercased_words(self):
        self.assertEqual(tokenize("Hello, World!"), ["hello", "world"])

    def test_hyphen_kept_as_one_token(self):
        self.assertEqual(tokenize("state-of-the-art model"), ["state-of-the-art", "model"])

    def test_no_stray_punctuation(self):
        for t in tokenize("c.d, e;f"):
            self.assertTrue(t.isalnum(), t)

    def test_words_are_lowercased(self):
        self.assertEqual(words("Hello World"), ["hello", "world"])

    def test_words_drop_digits(self):
        self.assertEqual(words("score 0.91 okay"), ["score", "okay"])


class TestStats(unittest.TestCase):
    def test_cv_constant_is_zero(self):
        self.assertEqual(cv([2.0, 2.0, 2.0]), 0.0)

    def test_cv_positive_for_varied(self):
        self.assertGreater(cv([1.0, 5.0, 2.0]), 0.0)

    def test_mtld_repetition_lower(self):
        repetitive = "cat dog cat dog cat dog cat dog cat dog cat dog cat dog cat dog"
        varied = "cat dog tree river cloud stone lamp bread chair ocean pencil window garden"
        self.assertLess(mtld(repetitive.split()), mtld(varied.split()))

    def test_mtld_short_returns_length(self):
        self.assertEqual(mtld(["a", "b"]), 2.0)


if __name__ == "__main__":
    unittest.main()
