"""Tests for table_stats, written from DESCRIPTION.md.

Assumption: a missing value (None) is left out of the calculation. pearson
drops a pair if either side is missing. The description does not say what
happens when too little data remains, or a column is constant, so those
cases are not tested.
"""
import copy
import math
import unittest

import table_stats


# Mean 5, sum of squared deviations 32, n = 8.
VALUES = [2, 4, 4, 4, 5, 5, 7, 9]
WITH_GAPS = [None, 2, 4, 4, None, 4, 5, 5, 7, 9, None]

# A: n=5, mean 3, variance 2.5.  B: n=6, mean 7, variance 14.
A = [1, 2, 3, 4, 5]
B = [2, 4, 6, 8, 10, 12]
T = -4 / math.sqrt(17 / 6)
DF = (17 / 6) ** 2 / (0.5 ** 2 / 4 + (7 / 3) ** 2 / 5)

X = [1, 2, 3, 4, 5]
Y = [2, 4, 5, 4, 5]
R = 6 / math.sqrt(60)


class Base(unittest.TestCase):
    def assertClose(self, actual, expected):
        self.assertIsNotNone(actual)
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9),
            f"{actual!r} != {expected!r}")

    def assertAllClose(self, actual, expected):
        actual = list(actual)
        self.assertEqual(len(actual), len(expected), actual)
        for a, e in zip(actual, expected):
            self.assertClose(a, e)


class ColumnMeansTests(Base):
    def test_means_are_by_column_not_row(self):
        table = [[1, 10], [2, 20], [6, 60]]
        self.assertAllClose(table_stats.column_means(table), [3, 30])

    def test_single_row(self):
        self.assertAllClose(table_stats.column_means([[4, -2, 0]]), [4, -2, 0])

    def test_non_integer_mean(self):
        self.assertAllClose(table_stats.column_means([[1], [2]]), [1.5])

    def test_missing_is_skipped_per_column(self):
        # Neither counted as zero nor causing the whole row to be dropped.
        table = [[1, None], [None, 20], [5, 40]]
        self.assertAllClose(table_stats.column_means(table), [3, 30])

    def test_missing_in_first_row(self):
        table = [[None, None], [2, 4], [4, 8]]
        self.assertAllClose(table_stats.column_means(table), [3, 6])

    def test_zero_is_not_missing(self):
        self.assertAllClose(table_stats.column_means([[0], [0], [6]]), [2])

    def test_input_unchanged(self):
        table = [[1, None], [3, 4]]
        before = copy.deepcopy(table)
        table_stats.column_means(table)
        self.assertEqual(table, before)


class SpreadTests(Base):
    def test_variance_divides_by_n_minus_1(self):
        self.assertClose(table_stats.sample_variance(VALUES), 32 / 7)

    def test_variance_of_two_values(self):
        self.assertClose(table_stats.sample_variance([1, 3]), 2)

    def test_variance_of_constant_is_zero(self):
        self.assertClose(table_stats.sample_variance([3, 3, 3]), 0)

    def test_variance_with_large_offset(self):
        # Catches the unstable "mean of squares minus squared mean" formula.
        values = [1e9 + v for v in (4, 7, 13, 16)]
        self.assertClose(table_stats.sample_variance(values), 30)

    def test_variance_skips_missing(self):
        self.assertClose(table_stats.sample_variance(WITH_GAPS), 32 / 7)

    def test_zero_is_not_missing(self):
        self.assertClose(table_stats.sample_variance([0, 2, None]), 2)

    def test_standard_error(self):
        self.assertClose(table_stats.standard_error(VALUES), math.sqrt(4 / 7))

    def test_standard_error_counts_only_present_values(self):
        self.assertClose(table_stats.standard_error(WITH_GAPS),
                         math.sqrt(4 / 7))

    def test_input_unchanged(self):
        for func in (table_stats.sample_variance, table_stats.standard_error):
            values = [3, None, 1, 2]
            func(values)
            self.assertEqual(values, [3, None, 1, 2])


class WelchTests(Base):
    def test_unequal_sizes_and_variances(self):
        self.assertAllClose(table_stats.welch_t(A, B), [T, DF])

    def test_swapping_samples_flips_sign_of_t_only(self):
        self.assertAllClose(table_stats.welch_t(B, A), [-T, DF])

    def test_equal_sizes_and_variances(self):
        self.assertAllClose(table_stats.welch_t([1, 2, 3], [4, 5, 6]),
                            [-3 / math.sqrt(2 / 3), 4])

    def test_one_constant_sample(self):
        self.assertAllClose(table_stats.welch_t([1, 2, 3], [2, 2, 2]), [0, 2])

    def test_missing_is_skipped_in_each_sample(self):
        a = [None] + A
        b = B[:3] + [None, None] + B[3:]
        self.assertAllClose(table_stats.welch_t(a, b), [T, DF])

    def test_input_unchanged(self):
        a, b = [1, None, 3, 4], [2, 5, None, 9]
        table_stats.welch_t(a, b)
        self.assertEqual((a, b), ([1, None, 3, 4], [2, 5, None, 9]))


class PearsonTests(Base):
    def test_known_value(self):
        self.assertClose(table_stats.pearson(X, Y), R)

    def test_perfect_positive_and_negative(self):
        self.assertClose(table_stats.pearson([1, 2, 3], [10, 20, 30]), 1)
        self.assertClose(table_stats.pearson([1, 2, 3], [30, 20, 10]), -1)

    def test_zero_correlation(self):
        self.assertClose(table_stats.pearson([-1, 0, 1], [1, 0, 1]), 0)

    def test_symmetric_and_invariant_to_scaling(self):
        self.assertClose(table_stats.pearson(Y, X), R)
        self.assertClose(table_stats.pearson([10 * v + 7 for v in X], Y), R)

    def test_missing_drops_the_whole_pair(self):
        x = [1, 2, None, 3, 4, 5, 100]
        y = [2, 4, 50, 5, 4, 5, None]
        self.assertClose(table_stats.pearson(x, y), R)

    def test_gaps_at_different_positions_keep_alignment(self):
        # Filtering each column separately would give equal lengths here
        # but pair the wrong values.
        x = [None, 1, 2, 3, 4, 5, 9]
        y = [7, 2, 4, 5, 4, 5, None]
        self.assertClose(table_stats.pearson(x, y), R)

    def test_input_unchanged(self):
        x, y = [1, None, 3, 4], [2, 5, None, 9]
        table_stats.pearson(x, y)
        self.assertEqual((x, y), ([1, None, 3, 4], [2, 5, None, 9]))


if __name__ == "__main__":
    unittest.main()
