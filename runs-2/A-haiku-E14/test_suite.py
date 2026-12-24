"""Unit tests for table_stats.py. Run with: python3 -m unittest test_suite"""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_simple_table(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, 4], [5, 6]]),
                         [3.0, 4.0])

    def test_missing_values_are_skipped(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, None], [5, 6]]),
                         [3.0, 4.0])

    def test_column_with_only_missing_values_gives_none(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]),
                         [None, 2.0])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[7, None]]), [7.0, None])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, squared deviations sum to 5, divided by n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_two_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2.0)

    def test_missing_values_are_ignored(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 3]), 2.0)

    def test_fewer_than_two_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([5])

    def test_fewer_than_two_present_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([None, 5])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # variance 5/3, divided by n = 4
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]),
                               math.sqrt(5 / 12))

    def test_missing_values_do_not_count_toward_n(self):
        # present values are [1, 3]: variance 2, n = 2, so SE = sqrt(1) = 1
        self.assertAlmostEqual(table_stats.standard_error([1, None, 3]), 1.0)

    def test_fewer_than_two_present_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([4, None])


class WelchTTest(unittest.TestCase):
    def test_known_value(self):
        # means 2 and 5, both variances 1, n = 3 each
        t, df = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(t, -3 / math.sqrt(2 / 3))
        self.assertAlmostEqual(df, 4.0)

    def test_equal_samples_give_zero_t(self):
        t, df = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(df, 4.0)

    def test_missing_values_are_ignored(self):
        t, df = table_stats.welch_t([1, None, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(t, -3 / math.sqrt(2 / 3))
        self.assertAlmostEqual(df, 4.0)

    def test_sign_follows_mean_difference(self):
        t_ab, _ = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        t_ba, _ = table_stats.welch_t([4, 5, 6], [1, 2, 3])
        self.assertAlmostEqual(t_ab, -t_ba)


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 2, 1]), -1.0)

    def test_known_value(self):
        # x = [1, 2, 3, 4], y = [1, 3, 2, 4]: sxy = 4, sxx = 5, syy = 5
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_missing_pairs_are_dropped(self):
        # Pairs with a missing side are removed, so the result equals the
        # correlation of the complete pairs alone.
        x = [1, 2, None, 4, 10]
        y = [2, 4, 6, None, 0]
        expected = table_stats.pearson([1, 2, 10], [2, 4, 0])
        self.assertAlmostEqual(table_stats.pearson(x, y), expected)

    def test_different_lengths_raise(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
