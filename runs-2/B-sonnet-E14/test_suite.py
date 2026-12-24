"""Tests for table_stats, written from DESCRIPTION.md.

Assumption: DESCRIPTION.md says a missing value is None but not what to do with
one. These tests expect missing values to be left out: per column in
column_means, per sample in sample_variance, standard_error and welch_t, and as
whole (x, y) pairs in pearson.

Behaviour the description does not define (empty input, too few values, zero
variance, unequal lengths) is not tested.
"""
import math
import unittest

import table_stats

# mean 5, sum of squared deviations 32, n 8
VALUES = [2, 4, 4, 4, 5, 5, 7, 9]

# means 3 and 7, variances 2.5 and 14
A = [1, 2, 3, 4, 5]
B = [2, 4, 6, 8, 10, 12]
T = -4 / math.sqrt(2.5 / 5 + 14 / 6)
DF = (2.5 / 5 + 14 / 6) ** 2 / ((2.5 / 5) ** 2 / 4 + (14 / 6) ** 2 / 5)

# Sxy 6, Sxx 10, Syy 6
X = [1, 2, 3, 4, 5]
Y = [2, 4, 5, 4, 5]
R = 6 / math.sqrt(60)


class ColumnMeansTests(unittest.TestCase):
    def check(self, table, expected):
        result = list(table_stats.column_means(table))
        self.assertEqual(len(result), len(expected))
        for got, want in zip(result, expected):
            self.assertAlmostEqual(got, want)

    def test_means_are_per_column(self):
        self.check([[1, 10, -1], [2, 20, 0], [6, 60, 1]], [3, 30, 0])

    def test_single_row(self):
        self.check([[4, 5]], [4, 5])

    def test_single_column(self):
        self.check([[1], [2]], [1.5])

    def test_missing_values_are_left_out_of_their_column_only(self):
        self.check([[1, None], [None, 4], [5, 8]], [3, 6])

    def test_missing_value_in_first_row(self):
        self.check([[None, 1], [2, 3]], [2, 2])

    def test_zero_is_not_missing(self):
        self.check([[0], [None], [4]], [2])

    def test_input_is_not_changed(self):
        table = [[1, None], [3, 4]]
        table_stats.column_means(table)
        self.assertEqual(table, [[1, None], [3, 4]])


class SampleVarianceTests(unittest.TestCase):
    def test_known_value_uses_n_minus_1(self):
        self.assertAlmostEqual(table_stats.sample_variance(VALUES), 32 / 7)

    def test_two_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([3, 3, 3]), 0)

    def test_large_offset_keeps_precision(self):
        values = [1e9 + v for v in (4, 7, 13, 16)]
        self.assertAlmostEqual(table_stats.sample_variance(values), 30, places=5)

    def test_missing_values_are_left_out(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([None, *VALUES, None]), 32 / 7)

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance([0, None, 2]), 2)

    def test_input_is_not_changed(self):
        values = [3, None, 1, 2]
        table_stats.sample_variance(values)
        self.assertEqual(values, [3, None, 1, 2])


class StandardErrorTests(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(
            table_stats.standard_error(VALUES), math.sqrt(32 / 7 / 8))

    def test_n_counts_only_present_values(self):
        self.assertAlmostEqual(
            table_stats.standard_error([None, *VALUES, None, None]),
            math.sqrt(32 / 7 / 8))

    def test_constant_values(self):
        self.assertAlmostEqual(table_stats.standard_error([5, 5, 5]), 0)


class WelchTTests(unittest.TestCase):
    def check(self, a, b, t, df):
        got_t, got_df = table_stats.welch_t(a, b)
        self.assertAlmostEqual(got_t, t)
        self.assertAlmostEqual(got_df, df)

    def test_unequal_sizes_and_variances(self):
        self.check(A, B, T, DF)

    def test_swapping_samples_flips_sign_of_t_only(self):
        self.check(B, A, -T, DF)

    def test_equal_sizes_and_variances(self):
        self.check([1, 2, 3], [4, 5, 6], -3 / math.sqrt(2 / 3), 4)

    def test_equal_means(self):
        self.check([1, 2, 3], [1, 2, 3], 0, 4)

    def test_one_constant_sample(self):
        self.check([5, 5, 5], [1, 2, 3], 3 / math.sqrt(1 / 3), 2)

    def test_missing_values_are_left_out(self):
        self.check([None, *A], [*B, None, None], T, DF)


class PearsonTests(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(table_stats.pearson(X, Y), R)

    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 5, 7]), 1)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [7, 5, 3]), -1)

    def test_uncorrelated(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 0, 1]), 0)

    def test_unchanged_by_shift_and_scale(self):
        x = [10 * v + 100 for v in X]
        y = [0.5 * v - 7 for v in Y]
        self.assertAlmostEqual(table_stats.pearson(x, y), R)

    def test_missing_values_drop_the_whole_pair(self):
        x = [None, 1, 2, 3, 100, 4, 5, None]
        y = [70, 2, 4, 5, None, 4, 5, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), R)


if __name__ == "__main__":
    unittest.main()
