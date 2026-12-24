"""Tests for table_stats. Expected values are worked out by hand."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_complete_table(self):
        self.assertEqual(table_stats.column_means([[1, 10], [3, 20]]), [2, 15])

    def test_missing_value_is_not_counted(self):
        # A missing value is not a zero: the mean of 2 and 4 is 3.
        table = [[2, 1], [None, 2], [4, 3]]
        self.assertEqual(table_stats.column_means(table), [3, 2])

    def test_column_with_all_values_missing(self):
        table = [[None, 1], [None, 3]]
        self.assertEqual(table_stats.column_means(table), [None, 2])

    def test_zero_is_a_value(self):
        self.assertEqual(table_stats.column_means([[0], [4]]), [2])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_uses_n_minus_one(self):
        # Mean 5, squared deviations sum to 32, n = 8.
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(table_stats.sample_variance(values), 32 / 7)

    def test_missing_values_are_ignored(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 3, None]), 2)

    def test_constant_values(self):
        self.assertEqual(table_stats.sample_variance([5, 5, 5]), 0)

    def test_fewer_than_two_values(self):
        for values in ([], [1], [None, None], [1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_complete_values(self):
        # Variance 4, n = 3.
        self.assertAlmostEqual(
            table_stats.standard_error([2, 4, 6]), 2 / math.sqrt(3))

    def test_n_counts_only_present_values(self):
        self.assertAlmostEqual(
            table_stats.standard_error([2, None, 4, None, 6]),
            2 / math.sqrt(3))

    def test_one_value(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([1, None])


class WelchTTest(unittest.TestCase):
    # a: mean 2, variance 1, n 3. b: mean 5, variance 20/3, n 4.
    # Squared standard errors: 1/3 and 5/3, with sum 2.
    A = [1, 2, 3]
    B = [2, 4, 6, 8]
    T = -3 / math.sqrt(2)
    DF = 4 / ((1 / 3) ** 2 / 2 + (5 / 3) ** 2 / 3)

    def check(self, result, t, df):
        self.assertAlmostEqual(result[0], t)
        self.assertAlmostEqual(result[1], df)

    def test_unequal_sizes_and_variances(self):
        self.check(table_stats.welch_t(self.A, self.B), self.T, self.DF)

    def test_swapped_samples_change_sign_only(self):
        self.check(table_stats.welch_t(self.B, self.A), -self.T, self.DF)

    def test_missing_values_are_ignored(self):
        result = table_stats.welch_t([None] + self.A, self.B + [None, None])
        self.check(result, self.T, self.DF)

    def test_sample_too_small(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1, None], self.B)


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 5, 7]), 1)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [7, 5, 3]), -1)

    def test_partial_correlation(self):
        # sxy = 4, sxx = 5, syy = 5.
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_pair_with_a_missing_value_is_dropped(self):
        x = [1, None, 2, 3, 100, 4]
        y = [1, 50, 3, 2, None, 4]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
