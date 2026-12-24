"""Tests for table_stats. Expected values are worked out by hand."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_mean_of_each_column(self):
        self.assertEqual(table_stats.column_means([[1, 10], [2, 20], [6, 60]]),
                         [3, 30])

    def test_missing_values_are_left_out(self):
        self.assertEqual(table_stats.column_means([[1, None], [None, 4], [5, 8]]),
                         [3, 6])

    def test_zero_is_not_missing(self):
        self.assertEqual(table_stats.column_means([[0], [4]]), [2])

    def test_column_with_no_values(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]),
                         [None, 2])


class SampleVarianceTest(unittest.TestCase):
    def test_uses_n_minus_one(self):
        # mean 5, sum of squares 32, n = 8
        self.assertAlmostEqual(
            table_stats.sample_variance([2, 4, 4, 4, 5, 5, 7, 9]), 32 / 7)

    def test_missing_values_are_left_out(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 3, None, 5]), 4)

    def test_too_few_values(self):
        for values in ([], [1], [None, 1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_complete_values(self):
        # variance 4, n = 3
        self.assertAlmostEqual(table_stats.standard_error([1, 3, 5]),
                               2 / math.sqrt(3))

    def test_missing_values_do_not_count_in_n(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 3, None, 5]),
            2 / math.sqrt(3))

    def test_too_few_values(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([1, None])


class WelchTTest(unittest.TestCase):
    # A: n = 3, mean 2, variance 1. B: n = 5, mean 6, variance 10.
    A = [1, 2, 3]
    B = [2, 4, 6, 8, 10]
    T = -4 / math.sqrt(7 / 3)
    DF = (7 / 3) ** 2 / ((1 / 3) ** 2 / 2 + 2 ** 2 / 4)

    def check(self, result, t, df):
        self.assertAlmostEqual(result[0], t)
        self.assertAlmostEqual(result[1], df)

    def test_unequal_sizes_and_variances(self):
        self.check(table_stats.welch_t(self.A, self.B), self.T, self.DF)

    def test_swapped_samples_change_sign_of_t(self):
        self.check(table_stats.welch_t(self.B, self.A), -self.T, self.DF)

    def test_missing_values_are_left_out(self):
        self.check(table_stats.welch_t([None] + self.A, self.B + [None, None]),
                   self.T, self.DF)

    def test_too_few_values(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1, None], [2, 3])
        with self.assertRaises(ValueError):
            table_stats.welch_t([2, 3], [1])


class PearsonTest(unittest.TestCase):
    def test_perfect_correlation(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 5, 7]), 1)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [7, 5, 3]), -1)

    def test_partial_correlation(self):
        # sxy = 3, sxx = 5, syy = 5
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4], [2, 1, 4, 3]), 0.6)

    def test_pairs_with_a_missing_value_are_left_out(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, None, 3, 4, 100],
                                [2, 1, 50, 4, 3, None]), 0.6)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
