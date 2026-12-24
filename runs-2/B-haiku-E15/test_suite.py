"""Unit tests for table_stats.py, based on DESCRIPTION.md.

Run with:  python -m unittest test_suite -v
"""

import math
import unittest

import table_stats


class ColumnMeansTests(unittest.TestCase):
    def test_basic_columns(self):
        table = [[1, 2], [3, 4], [5, 6]]
        result = table_stats.column_means(table)
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 3.0)
        self.assertAlmostEqual(result[1], 4.0)

    def test_single_row(self):
        result = table_stats.column_means([[7.5, -2.0, 0.0]])
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 7.5)
        self.assertAlmostEqual(result[1], -2.0)
        self.assertAlmostEqual(result[2], 0.0)

    def test_non_integer_means(self):
        result = table_stats.column_means([[1], [2], [4]])
        self.assertAlmostEqual(result[0], 7.0 / 3.0)

    def test_none_is_treated_as_missing(self):
        # Missing values (None) are left out of each column's mean.
        table = [[1, None], [3, 4], [None, 6]]
        result = table_stats.column_means(table)
        self.assertAlmostEqual(result[0], 2.0)  # mean of 1, 3
        self.assertAlmostEqual(result[1], 5.0)  # mean of 4, 6


class SampleVarianceTests(unittest.TestCase):
    def test_known_values(self):
        # mean 3, squared deviations 4+1+0+1+4 = 10, n-1 = 4
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4, 5]), 2.5)

    def test_uses_n_minus_one(self):
        # mean 2, squared deviations 1+0+1 = 2, n-1 = 2 -> 1.0 (not 2/3)
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3]), 1.0)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([4, 4, 4, 4]), 0.0)

    def test_none_is_treated_as_missing(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 2, 3, 4, 5]), 2.5
        )


class StandardErrorTests(unittest.TestCase):
    def test_known_value(self):
        # variance 2.5, n = 5 -> sqrt(2.5 / 5) = sqrt(0.5)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, 5]), math.sqrt(0.5)
        )

    def test_equals_sd_over_root_n(self):
        values = [2.0, 7.0, 1.0, 8.0, 2.0, 8.0]
        var = table_stats.sample_variance(values)
        expected = math.sqrt(var) / math.sqrt(len(values))
        self.assertAlmostEqual(table_stats.standard_error(values), expected)

    def test_constant_values_have_zero_error(self):
        self.assertAlmostEqual(table_stats.standard_error([3, 3, 3]), 0.0)

    def test_none_is_treated_as_missing(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 2, 3, 4, 5]),
            math.sqrt(0.5),
        )


class WelchTTests(unittest.TestCase):
    # a = [1..5]: mean 3, variance 2.5
    # b = [2,4,6,8,10]: mean 6, variance 10
    # se^2 = 2.5/5 + 10/5 = 2.5
    # t = (3 - 6) / sqrt(2.5)
    # df = 2.5^2 / ((0.5^2)/4 + (2^2)/4) = 6.25 / 1.0625

    def setUp(self):
        self.a = [1, 2, 3, 4, 5]
        self.b = [2, 4, 6, 8, 10]

    def test_returns_pair(self):
        result = table_stats.welch_t(self.a, self.b)
        self.assertEqual(len(result), 2)

    def test_known_t_and_df(self):
        t, df = table_stats.welch_t(self.a, self.b)
        self.assertAlmostEqual(t, -3.0 / math.sqrt(2.5), places=9)
        self.assertAlmostEqual(df, 6.25 / 1.0625, places=9)

    def test_sign_follows_first_sample_mean(self):
        # Assumes t = (mean(a) - mean(b)) / se.
        t_ab, _ = table_stats.welch_t(self.a, self.b)
        t_ba, _ = table_stats.welch_t(self.b, self.a)
        self.assertLess(t_ab, 0)
        self.assertAlmostEqual(t_ab, -t_ba, places=9)

    def test_identical_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3, 4], [1, 2, 3, 4])
        self.assertAlmostEqual(t, 0.0, places=12)

    def test_equal_sizes_and_variances_give_df_near_two_n_minus_two(self):
        # Equal n and equal variances: Welch df reduces to 2n - 2.
        a = [1, 2, 3, 4, 5]
        b = [11, 12, 13, 14, 15]
        _, df = table_stats.welch_t(a, b)
        self.assertAlmostEqual(df, 8.0, places=9)

    def test_none_is_treated_as_missing(self):
        t_clean, df_clean = table_stats.welch_t(self.a, self.b)
        t_none, df_none = table_stats.welch_t(
            self.a + [None], [None] + self.b
        )
        self.assertAlmostEqual(t_none, t_clean, places=9)
        self.assertAlmostEqual(df_none, df_clean, places=9)


class PearsonTests(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]), 1.0
        )

    def test_perfect_negative(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [10, 8, 6, 4, 2]), -1.0
        )

    def test_known_partial_correlation(self):
        # dx = [-1, 0, 1], dy = [-1, 1, 0]; sum(dx*dy) = 1;
        # sum(dx^2) = 2, sum(dy^2) = 2 -> r = 1 / 2
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 3, 2]), 0.5)

    def test_symmetric(self):
        x = [1.0, 3.0, 2.0, 5.0]
        y = [2.0, 1.0, 4.0, 3.0]
        self.assertAlmostEqual(
            table_stats.pearson(x, y), table_stats.pearson(y, x), places=12
        )

    def test_result_within_bounds(self):
        x = [0.3, 1.7, 2.2, 4.8, 5.1]
        y = [1.0, 0.2, 3.9, 2.5, 4.4]
        r = table_stats.pearson(x, y)
        self.assertGreaterEqual(r, -1.0 - 1e-12)
        self.assertLessEqual(r, 1.0 + 1e-12)

    def test_pairs_with_none_are_dropped(self):
        # Pairs with a missing value in either column are removed.
        x = [1, 2, None, 4, 5]
        y = [2, 4, 6, 8, 10]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)


if __name__ == "__main__":
    unittest.main()
