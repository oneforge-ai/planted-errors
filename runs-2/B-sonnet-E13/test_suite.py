"""Tests for table_stats, written from DESCRIPTION.md.

Assumption: DESCRIPTION.md defines a missing value (None) but does not say how
to treat one. These tests expect it to be left out of the calculation: per
column in column_means, per sample in welch_t, and as a whole (x, y) pair in
pearson. The tests that depend on this are in classes named *Missing*.

Behaviour the description leaves open (too few values, constant columns in
pearson, unequal lengths) is not tested.
"""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def assertMeans(self, table, expected):
        result = list(table_stats.column_means(table))
        self.assertEqual(len(result), len(expected))
        for got, want in zip(result, expected):
            self.assertAlmostEqual(got, want)

    def test_more_rows_than_columns(self):
        self.assertMeans([[1, 10], [2, 20], [6, 60]], [3, 30])

    def test_more_columns_than_rows(self):
        self.assertMeans([[1, 2, 3], [3, 6, 11]], [2, 4, 7])

    def test_single_row(self):
        self.assertMeans([[4, -5, 0]], [4, -5, 0])

    def test_non_integer_mean(self):
        self.assertMeans([[1], [2]], [1.5])

    def test_input_not_modified(self):
        table = [[1, 2], [3, 4]]
        table_stats.column_means(table)
        self.assertEqual(table, [[1, 2], [3, 4]])


class ColumnMeansMissingTest(unittest.TestCase):
    def test_missing_left_out_per_column(self):
        result = list(table_stats.column_means([[1, None], [None, 4], [5, 8]]))
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 3)
        self.assertAlmostEqual(result[1], 6)

    def test_zero_is_not_missing(self):
        result = list(table_stats.column_means([[0], [None], [4]]))
        self.assertAlmostEqual(result[0], 2)


class SampleVarianceTest(unittest.TestCase):
    def test_known_value_uses_n_minus_1(self):
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(table_stats.sample_variance(values), 32 / 7)

    def test_two_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([5, 5, 5]), 0)

    def test_large_offset_keeps_precision(self):
        values = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
        self.assertAlmostEqual(table_stats.sample_variance(values), 30, places=6)

    def test_input_not_modified(self):
        values = [3, 1, 2]
        table_stats.sample_variance(values)
        self.assertEqual(values, [3, 1, 2])


class SampleVarianceMissingTest(unittest.TestCase):
    def test_missing_left_out(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([None, 1, 0, None, 5]), 7)


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(
            table_stats.standard_error(values), math.sqrt(4 / 7))

    def test_two_values(self):
        self.assertAlmostEqual(table_stats.standard_error([1, 3]), 1)


class StandardErrorMissingTest(unittest.TestCase):
    def test_missing_not_counted_in_n(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 3, None]), 1)


class WelchTTest(unittest.TestCase):
    # Unequal sizes and variances, so pooled-variance formulas give
    # different answers.
    A = [1, 2, 3, 4, 5]
    B = [2, 4, 6, 8]
    T = -2 / math.sqrt(13 / 6)
    DF = (13 / 6) ** 2 / (0.5 ** 2 / 4 + (5 / 3) ** 2 / 3)

    def check(self, a, b, t, df):
        got_t, got_df = table_stats.welch_t(a, b)
        self.assertAlmostEqual(got_t, t)
        self.assertAlmostEqual(got_df, df)

    def test_known_value(self):
        self.check(self.A, self.B, self.T, self.DF)

    def test_swapping_samples_flips_sign_only(self):
        self.check(self.B, self.A, -self.T, self.DF)

    def test_equal_means(self):
        self.check([1, 3], [0, 4], 0, (1 + 4) ** 2 / (1 + 16))


class WelchTMissingTest(unittest.TestCase):
    def test_missing_left_out_of_each_sample(self):
        got_t, got_df = table_stats.welch_t(
            [1, None, 2, 3, 4, 5], [2, 4, None, 6, 8, None])
        self.assertAlmostEqual(got_t, WelchTTest.T)
        self.assertAlmostEqual(got_df, WelchTTest.DF)


class PearsonTest(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]),
            math.sqrt(0.6))

    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 4], [12, 14, 18]), 1)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 4], [-3, -6, -12]), -1)

    def test_uncorrelated(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 2, 1]), 0)


class PearsonMissingTest(unittest.TestCase):
    def test_missing_drops_whole_pair(self):
        x = [1, 2, None, 3, 4, 100, 5]
        y = [2, 4, -50, 5, 4, None, 5]
        self.assertAlmostEqual(table_stats.pearson(x, y), math.sqrt(0.6))


if __name__ == "__main__":
    unittest.main()
