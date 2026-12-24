"""Unit tests for table_stats.py, based on DESCRIPTION.md.

Expected values are computed by hand from the textbook formulas, so the
tests do not depend on the module's own implementation.

Assumptions (DESCRIPTION.md says "A missing value is None" but does not spell
out every case):
  * None entries are dropped before computing a statistic.
  * Variance and standard error use the sample (n - 1) denominator.
"""

import math
import unittest

import table_stats


class ColumnMeansTests(unittest.TestCase):
    def test_simple_table(self):
        table = [[1, 2], [3, 4]]
        self.assertEqual(table_stats.column_means(table), [2.0, 3.0])

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[5, 7, 9]]), [5.0, 7.0, 9.0])

    def test_non_integer_means(self):
        table = [[1.0, 10.0], [2.0, 20.0], [6.0, 60.0]]
        means = table_stats.column_means(table)
        self.assertAlmostEqual(means[0], 3.0)
        self.assertAlmostEqual(means[1], 30.0)

    def test_none_is_ignored_in_mean(self):
        # Column 0 mean over present values: (1 + 3) / 2 = 2.
        # Column 1 mean over present values: (4 + 8) / 2 = 6.
        table = [[1, None], [3, 4], [None, 8]]
        means = table_stats.column_means(table)
        self.assertAlmostEqual(means[0], 2.0)
        self.assertAlmostEqual(means[1], 6.0)

    def test_negative_values(self):
        table = [[-1, 1], [-3, 3]]
        self.assertEqual(table_stats.column_means(table), [-2.0, 2.0])


class SampleVarianceTests(unittest.TestCase):
    def test_known_values(self):
        # mean 2.5, squared deviations sum 5, n - 1 = 3 -> 5/3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_uses_n_minus_one(self):
        # [1, 3]: mean 2, deviations sum of squares 2, n - 1 = 1 -> 2
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2.0)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([4, 4, 4]), 0.0)

    def test_none_is_ignored(self):
        # Equivalent to [1, 3]
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 3]), 2.0)

    def test_shift_invariance(self):
        base = table_stats.sample_variance([1, 2, 3, 4])
        shifted = table_stats.sample_variance([101, 102, 103, 104])
        self.assertAlmostEqual(base, shifted)


class StandardErrorTests(unittest.TestCase):
    def test_known_value(self):
        # sqrt(sample variance / n) = sqrt((5/3) / 4)
        expected = math.sqrt((5 / 3) / 4)
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]), expected)

    def test_two_values(self):
        # variance of [1, 3] is 2, n = 2 -> sqrt(2 / 2) = 1
        self.assertAlmostEqual(table_stats.standard_error([1, 3]), 1.0)

    def test_none_is_ignored(self):
        # Equivalent to [1, 3]
        self.assertAlmostEqual(table_stats.standard_error([1, None, 3]), 1.0)

    def test_decreases_with_more_data(self):
        small = table_stats.standard_error([1, 2, 3, 4])
        large = table_stats.standard_error([1, 2, 3, 4] * 4)
        self.assertLess(large, small)


class WelchTTests(unittest.TestCase):
    # a = [1, 2, 3]: mean 2, sample variance 1
    # b = [2, 4, 6]: mean 4, sample variance 4
    # se^2 = 1/3 + 4/3 = 5/3
    # t  = (2 - 4) / sqrt(5/3)
    # df = (5/3)^2 / ((1/3)^2 / 2 + (4/3)^2 / 2) = 50/17

    def setUp(self):
        self.a = [1, 2, 3]
        self.b = [2, 4, 6]

    def test_t_value(self):
        t, _ = table_stats.welch_t(self.a, self.b)
        self.assertAlmostEqual(t, -2 / math.sqrt(5 / 3))

    def test_degrees_of_freedom(self):
        _, df = table_stats.welch_t(self.a, self.b)
        self.assertAlmostEqual(df, 50 / 17)

    def test_returns_pair(self):
        result = table_stats.welch_t(self.a, self.b)
        self.assertEqual(len(result), 2)

    def test_swapping_samples_negates_t(self):
        t_ab, df_ab = table_stats.welch_t(self.a, self.b)
        t_ba, df_ba = table_stats.welch_t(self.b, self.a)
        self.assertAlmostEqual(t_ab, -t_ba)
        self.assertAlmostEqual(df_ab, df_ba)

    def test_equal_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)

    def test_none_is_ignored(self):
        t1, df1 = table_stats.welch_t([1, None, 2, 3], [2, 4, None, 6])
        t2, df2 = table_stats.welch_t(self.a, self.b)
        self.assertAlmostEqual(t1, t2)
        self.assertAlmostEqual(df1, df2)


class PearsonTests(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_known_value(self):
        # x = [1, 2, 3, 4], y = [1, 3, 2, 4]
        # cov (n-scaled) = sum((x-2.5)(y-2.5)) = 4
        # Sxx = 5, Syy = 5 -> r = 4 / 5 = 0.8
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_invariant_to_positive_scaling_and_shift(self):
        r1 = table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4])
        r2 = table_stats.pearson([10, 20, 30, 40], [5, 15, 10, 20])
        self.assertAlmostEqual(r1, r2)

    def test_none_pairs_are_dropped(self):
        # Pair at index 2 has a missing x, so it is removed.
        # Remaining x = [1, 2, 4], y = [2, 4, 8]: y = 2x, so r = 1.
        x = [1, 2, None, 4]
        y = [2, 4, 6, 8]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)


if __name__ == "__main__":
    unittest.main()
