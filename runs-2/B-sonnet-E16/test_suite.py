"""Tests for table_stats.

DESCRIPTION.md does not spell out the points below, so these tests assume:

* Missing values (None) are left out, and n counts only the values present.
* pearson drops a whole (x, y) pair when either side is missing.
* welch_t takes mean(a) - mean(b) and drops missing values per sample.
* column_means returns one mean per column, in column order.
* When a result is undefined (too few values, zero spread), the function may
  raise ValueError or ZeroDivisionError, or give None or NaN (for welch_t, as
  the result or as t), but must not give an ordinary number.
"""
import copy
import math
import unittest

import table_stats


class StatsTestCase(unittest.TestCase):
    def assertClose(self, actual, expected):
        self.assertIsNotNone(actual)
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12),
            f"{actual!r} != {expected!r}",
        )

    def assertAllClose(self, actual, expected):
        actual = list(actual)
        self.assertEqual(len(actual), len(expected))
        for a, e in zip(actual, expected):
            self.assertClose(a, e)

    def assertUndefined(self, func, *args):
        try:
            result = func(*args)
        except (ValueError, ZeroDivisionError):  # StatisticsError is a ValueError
            return
        # For a (t, df) tuple only t is checked.
        first = result[0] if isinstance(result, (tuple, list)) else result
        self.assertTrue(
            first is None or math.isnan(first),
            f"expected an undefined result, got {result!r}",
        )


class ColumnMeansTest(StatsTestCase):
    def test_basic(self):
        table = [[1, 10, -1], [2, 20, 1], [6, 60, 0]]
        self.assertAllClose(table_stats.column_means(table), [3, 30, 0])

    def test_non_integer_mean(self):
        self.assertAllClose(table_stats.column_means([[1, 0.5], [2, 1.0]]),
                            [1.5, 0.75])

    def test_single_row(self):
        self.assertAllClose(table_stats.column_means([[4, 5, 6]]), [4, 5, 6])

    def test_single_column(self):
        self.assertAllClose(table_stats.column_means([[1], [2], [3]]), [2])

    def test_missing_values_are_skipped_per_column(self):
        table = [[1, None], [None, 4], [5, 8]]
        self.assertAllClose(table_stats.column_means(table), [3, 6])

    def test_zero_is_not_missing(self):
        self.assertAllClose(table_stats.column_means([[0], [None], [4]]), [2])

    def test_does_not_modify_input(self):
        table = [[1, None], [3, 4]]
        before = copy.deepcopy(table)
        table_stats.column_means(table)
        self.assertEqual(table, before)


class SampleVarianceTest(StatsTestCase):
    VALUES = [2, 4, 4, 4, 5, 5, 7, 9]  # mean 5, squared deviations sum to 32

    def test_uses_n_minus_1(self):
        self.assertClose(table_stats.sample_variance(self.VALUES), 32 / 7)

    def test_two_values(self):
        self.assertClose(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertClose(table_stats.sample_variance([3, 3, 3]), 0)

    def test_negative_values(self):
        self.assertClose(table_stats.sample_variance([-3, -1, 1, 3]), 20 / 3)

    def test_large_offset_keeps_precision(self):
        values = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
        self.assertClose(table_stats.sample_variance(values), 30)

    def test_missing_values_are_skipped(self):
        self.assertClose(
            table_stats.sample_variance([None, 1, None, 3, None]), 2)

    def test_zero_is_not_missing(self):
        self.assertClose(table_stats.sample_variance([0, None, 2]), 2)

    def test_too_few_values(self):
        for values in ([], [5], [None, None], [5, None]):
            with self.subTest(values=values):
                self.assertUndefined(table_stats.sample_variance, values)

    def test_does_not_modify_input(self):
        values = [3, None, 1, 2]
        table_stats.sample_variance(values)
        self.assertEqual(values, [3, None, 1, 2])


class StandardErrorTest(StatsTestCase):
    def test_basic(self):
        # variance 32/7, n = 8
        self.assertClose(
            table_stats.standard_error([2, 4, 4, 4, 5, 5, 7, 9]),
            math.sqrt(4 / 7))

    def test_constant_values(self):
        self.assertClose(table_stats.standard_error([7, 7, 7]), 0)

    def test_n_excludes_missing_values(self):
        # variance 2, n = 2, so the standard error is 1
        self.assertClose(
            table_stats.standard_error([1, None, None, 3, None]), 1)

    def test_too_few_values(self):
        for values in ([], [5], [None, 5]):
            with self.subTest(values=values):
                self.assertUndefined(table_stats.standard_error, values)


class WelchTTest(StatsTestCase):
    A = [1, 2, 3, 4, 5]        # mean 3, variance 2.5
    B = [2, 4, 6, 8, 10, 12]   # mean 7, variance 14
    T = -4 / math.sqrt(17 / 6)
    DF = (17 / 6) ** 2 / (0.5 ** 2 / 4 + (7 / 3) ** 2 / 5)

    def check(self, a, b, t, df):
        actual_t, actual_df = table_stats.welch_t(a, b)
        self.assertClose(actual_t, t)
        self.assertClose(actual_df, df)

    def test_unequal_sizes_and_variances(self):
        self.check(self.A, self.B, self.T, self.DF)

    def test_swapping_samples_flips_sign(self):
        self.check(self.B, self.A, -self.T, self.DF)

    def test_equal_sizes_and_variances(self):
        self.check([1, 2, 3], [4, 5, 6], -3 / math.sqrt(2 / 3), 4)

    def test_equal_means(self):
        self.check([1, 2, 3], [1, 2, 3], 0, 4)

    def test_one_constant_sample(self):
        # mean difference 3, standard error sqrt(1/3), df = n_b - 1
        self.check([5, 5, 5], [1, 2, 3], 3 * math.sqrt(3), 2)

    def test_missing_values_are_skipped_per_sample(self):
        self.check([None] + self.A, self.B + [None, None], self.T, self.DF)

    def test_too_few_values(self):
        for a, b in (([], [1, 2]), ([1], [1, 2]), ([1, 2], [3, None])):
            with self.subTest(a=a, b=b):
                self.assertUndefined(table_stats.welch_t, a, b)

    def test_both_samples_constant(self):
        self.assertUndefined(table_stats.welch_t, [1, 1, 1], [2, 2, 2])


class PearsonTest(StatsTestCase):
    X = [1, 2, 3, 4, 5]
    Y = [2, 4, 5, 4, 5]
    R = math.sqrt(0.6)

    def test_known_value(self):
        self.assertClose(table_stats.pearson(self.X, self.Y), self.R)

    def test_perfect_positive(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [3, 5, 7]), 1)

    def test_perfect_negative(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [7, 5, 3]), -1)

    def test_uncorrelated(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [1, 2, 1]), 0)

    def test_symmetric(self):
        self.assertClose(table_stats.pearson(self.Y, self.X), self.R)

    def test_unchanged_by_shift_and_scale(self):
        x = [10 * v - 7 for v in self.X]
        self.assertClose(table_stats.pearson(x, self.Y), self.R)

    def test_missing_values_drop_the_whole_pair(self):
        x = [1, 100, 2, 3, None, 4, 5, None]
        y = [2, None, 4, 5, -50, 4, 5, None]
        self.assertClose(table_stats.pearson(x, y), self.R)

    def test_constant_column(self):
        self.assertUndefined(table_stats.pearson, [1, 1, 1], [1, 2, 3])

    def test_too_few_pairs(self):
        for x, y in (([], []), ([1], [2]), ([1, None, 3], [None, 2, 4])):
            with self.subTest(x=x, y=y):
                self.assertUndefined(table_stats.pearson, x, y)


if __name__ == "__main__":
    unittest.main()
