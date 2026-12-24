"""Tests for table_stats, written from DESCRIPTION.md.

DESCRIPTION.md says a missing value is None but not how to treat one. These
tests assume the usual convention:

* missing values are left out, and n counts only the values that are present;
* column_means works column by column, not by dropping whole rows;
* pearson drops a pair if either of its two values is missing;
* welch_t is (mean(a) - mean(b)) / standard error of that difference.

Where a result is mathematically undefined (too few values, zero variance),
the description names no behaviour, so None, NaN or an ordinary error are all
accepted. Returning a number is not.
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

    def assertUndefined(self, func, *args):
        try:
            result = func(*args)
        except (ValueError, ArithmeticError):  # includes StatisticsError
            return
        values = result if isinstance(result, tuple) else (result,)
        # For welch_t, t (the first item) must be undefined.
        first = values[0]
        self.assertTrue(
            first is None or math.isnan(first),
            f"expected an undefined result, got {result!r}",
        )


class ColumnMeansTests(StatsTestCase):
    def check(self, table, expected):
        result = list(table_stats.column_means(table))
        self.assertEqual(len(result), len(expected))
        for actual, wanted in zip(result, expected):
            self.assertClose(actual, wanted)

    def test_means_are_per_column(self):
        self.check([[1, 10], [2, 20], [6, 60]], [3, 30])

    def test_single_row(self):
        self.check([[4, -5, 0]], [4, -5, 0])

    def test_single_column(self):
        self.check([[1], [2]], [1.5])

    def test_missing_value_is_skipped_only_in_its_column(self):
        self.check([[1, 10], [None, 20], [5, 60]], [3, 30])

    def test_missing_value_in_first_row(self):
        self.check([[None, 1], [4, 3]], [4, 2])

    def test_zero_is_not_missing(self):
        self.check([[0], [0], [6]], [2])

    def test_column_with_no_values(self):
        try:
            result = list(table_stats.column_means([[None, 1], [None, 3]]))
        except (ValueError, ArithmeticError):
            return
        self.assertTrue(result[0] is None or math.isnan(result[0]), result)
        self.assertClose(result[1], 2)

    def test_input_is_not_changed(self):
        table = [[1, None], [3, 4]]
        original = copy.deepcopy(table)
        table_stats.column_means(table)
        self.assertEqual(table, original)


class SampleVarianceTests(StatsTestCase):
    def test_uses_n_minus_one(self):
        self.assertClose(
            table_stats.sample_variance([2, 4, 4, 4, 5, 5, 7, 9]), 32 / 7)

    def test_two_values(self):
        self.assertClose(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertClose(table_stats.sample_variance([5, 5, 5]), 0)

    def test_negative_values(self):
        self.assertClose(table_stats.sample_variance([-1, -2, -3]), 1)

    def test_large_offset_keeps_precision(self):
        values = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
        self.assertClose(table_stats.sample_variance(values), 30)

    def test_missing_values_are_left_out(self):
        self.assertClose(
            table_stats.sample_variance([None, 1, None, 3, None]), 2)

    def test_zero_is_not_missing(self):
        self.assertClose(table_stats.sample_variance([0, 2]), 2)

    def test_too_few_values(self):
        for values in ([], [1], [None, None], [1, None]):
            with self.subTest(values=values):
                self.assertUndefined(table_stats.sample_variance, values)

    def test_input_is_not_changed(self):
        values = [3, None, 1, 2]
        table_stats.sample_variance(values)
        self.assertEqual(values, [3, None, 1, 2])


class StandardErrorTests(StatsTestCase):
    def test_known_value(self):
        # variance 20/3, n = 4
        self.assertClose(
            table_stats.standard_error([2, 4, 6, 8]), math.sqrt(5 / 3))

    def test_constant_values(self):
        self.assertClose(table_stats.standard_error([3, 3, 3]), 0)

    def test_n_counts_only_present_values(self):
        self.assertClose(
            table_stats.standard_error([2, None, 4, 6, None, 8]),
            math.sqrt(5 / 3))

    def test_too_few_values(self):
        for values in ([], [1], [None, 1]):
            with self.subTest(values=values):
                self.assertUndefined(table_stats.standard_error, values)


class WelchTTests(StatsTestCase):
    # a: n=4, mean 2.5, var 5/3.  b: n=6, mean 7, var 14.
    A = [1, 2, 3, 4]
    B = [2, 4, 6, 8, 10, 12]
    QA = (5 / 3) / 4
    QB = 14 / 6
    T = (2.5 - 7) / math.sqrt(QA + QB)
    DF = (QA + QB) ** 2 / (QA ** 2 / 3 + QB ** 2 / 5)

    def check(self, a, b, t, df):
        actual_t, actual_df = table_stats.welch_t(a, b)
        self.assertClose(actual_t, t)
        self.assertClose(actual_df, df)

    def test_unequal_sizes_and_variances(self):
        self.check(self.A, self.B, self.T, self.DF)

    def test_swapping_samples_flips_sign_of_t(self):
        self.check(self.B, self.A, -self.T, self.DF)

    def test_equal_means(self):
        self.check([1, 2, 3], [1, 2, 3], 0, 4)

    def test_missing_values_are_left_out(self):
        self.check([None] + self.A, self.B + [None, None], self.T, self.DF)

    def test_one_constant_sample(self):
        # Only a contributes variance, so df is len(a) - 1.
        self.check([1, 2, 3], [5, 5, 5, 5], -3 * math.sqrt(3), 2)

    def test_both_constant_and_equal(self):
        self.assertUndefined(table_stats.welch_t, [2, 2], [2, 2])

    def test_too_few_values(self):
        for a, b in (([1], [1, 2]), ([1, 2], [1]), ([1, None], [1, 2])):
            with self.subTest(a=a, b=b):
                self.assertUndefined(table_stats.welch_t, a, b)


class PearsonTests(StatsTestCase):
    def test_perfect_positive(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [12, 14, 16]), 1)

    def test_perfect_negative(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [3, 2, 1]), -1)

    def test_partial_correlation(self):
        self.assertClose(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]), 0.8)

    def test_uncorrelated(self):
        self.assertClose(table_stats.pearson([-1, 0, 1], [1, 0, 1]), 0)

    def test_symmetric(self):
        x, y = [1, 2, 4, 8], [3, 1, 4, 1]
        self.assertClose(table_stats.pearson(x, y), table_stats.pearson(y, x))

    def test_missing_values_drop_the_whole_pair(self):
        x = [1, None, 2, 3, 100, 4, 5]
        y = [2, -50, 1, 4, None, 3, 5]
        self.assertClose(table_stats.pearson(x, y), 0.8)

    def test_constant_column(self):
        self.assertUndefined(table_stats.pearson, [1, 1, 1], [1, 2, 3])
        self.assertUndefined(table_stats.pearson, [1, 2, 3], [1, 1, 1])

    def test_too_few_complete_pairs(self):
        self.assertUndefined(table_stats.pearson, [1, None, 3], [None, 2, 3])


if __name__ == "__main__":
    unittest.main()
