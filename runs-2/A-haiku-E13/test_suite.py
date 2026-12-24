"""Unit tests for table_stats.py, following the rules in DESCRIPTION.md."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_simple_table(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, 4]]), [2.0, 3.0])

    def test_missing_values_are_skipped(self):
        table = [[1, None], [3, 4], [None, 8]]
        self.assertEqual(table_stats.column_means(table), [2.0, 6.0])

    def test_column_with_only_missing_values_gives_none(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]), [None, 2.0])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, squared deviations sum to 5, n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_missing_values_are_skipped(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 2, 3, 4]), 5 / 3
        )

    def test_two_values(self):
        # mean 1.5, squared deviations sum to 0.5, n - 1 = 1
        self.assertAlmostEqual(table_stats.sample_variance([1, 2]), 0.5)

    def test_too_few_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([5])

    def test_too_few_values_after_missing_removed_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([None, 5])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # variance 5/3, n = 4 -> sqrt(5/12)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4]), math.sqrt(5 / 12)
        )

    def test_missing_values_are_skipped(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 2, 3, 4]), math.sqrt(5 / 12)
        )


class WelchTTest(unittest.TestCase):
    def test_known_values(self):
        # a: mean 2.5, s^2 = 5/3; b: mean 5, s^2 = 20/3; n = 4 each
        # t = -2.5 / sqrt(25/12) = -sqrt(3); df = 75/17
        t, df = table_stats.welch_t([1, 2, 3, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(t, -math.sqrt(3))
        self.assertAlmostEqual(df, 75 / 17)

    def test_identical_samples(self):
        t, df = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(df, 4.0)

    def test_missing_values_are_skipped(self):
        t, df = table_stats.welch_t([1, None, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(df, 4.0)

    def test_sign_follows_mean_difference(self):
        t_ab, _ = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        t_ba, _ = table_stats.welch_t([4, 5, 6], [1, 2, 3])
        self.assertLess(t_ab, 0)
        self.assertAlmostEqual(t_ab, -t_ba)


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_known_value(self):
        # sxy = 4, sxx = syy = 5
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_missing_values_are_skipped(self):
        r = table_stats.pearson([1, 2, 3, 4, None], [1, 3, 2, 4, 100])
        self.assertAlmostEqual(r, 0.8)

    def test_missing_in_either_column_drops_the_pair(self):
        # remaining pairs: (2, 3), (3, 2), (4, 4) -> r = 0.5
        r = table_stats.pearson([1, 2, 3, 4], [None, 3, 2, 4])
        self.assertAlmostEqual(r, 0.5)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
