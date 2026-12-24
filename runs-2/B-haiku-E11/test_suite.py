"""Unit tests for table_stats.py.

Expected values are worked out by hand from the textbook formulas in
DESCRIPTION.md, so the tests do not depend on the module's own code.

Assumptions where DESCRIPTION.md is silent:
  * A value of None is missing and is ignored (column_means, sample_variance,
    standard_error, welch_t). For pearson, a pair is dropped if either side
    is None (pairwise deletion).
  * sample_variance uses the n - 1 denominator (unbiased).
  * welch_t returns (t, df) with t = (mean_a - mean_b) / sqrt(va/na + vb/nb)
    and df from the Welch-Satterthwaite equation.
"""

import math
import unittest

import table_stats


def _almost(test, actual, expected, places=9):
    """Assert two floats are equal to within `places` decimal places."""
    test.assertAlmostEqual(actual, expected, places=places)


class TestColumnMeans(unittest.TestCase):

    def test_simple_table(self):
        table = [[1, 2], [3, 4], [5, 6]]
        result = table_stats.column_means(table)
        self.assertEqual(len(result), 2)
        _almost(self, result[0], 3.0)
        _almost(self, result[1], 4.0)

    def test_single_row_is_its_own_mean(self):
        result = table_stats.column_means([[7.5, -2.0, 0.0]])
        self.assertEqual(len(result), 3)
        _almost(self, result[0], 7.5)
        _almost(self, result[1], -2.0)
        _almost(self, result[2], 0.0)

    def test_fractional_means(self):
        table = [[1, 10], [2, 20], [4, 40]]
        result = table_stats.column_means(table)
        _almost(self, result[0], 7.0 / 3.0)
        _almost(self, result[1], 70.0 / 3.0)

    def test_none_is_ignored(self):
        table = [[1, None], [3, 4], [None, 6]]
        result = table_stats.column_means(table)
        _almost(self, result[0], 2.0)  # mean of 1 and 3
        _almost(self, result[1], 5.0)  # mean of 4 and 6

    def test_negative_values(self):
        table = [[-1, 5], [-3, 5], [-5, 5]]
        result = table_stats.column_means(table)
        _almost(self, result[0], -3.0)
        _almost(self, result[1], 5.0)


class TestSampleVariance(unittest.TestCase):

    def test_known_dataset(self):
        # mean 5, squared deviations sum to 32, n - 1 = 7
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        _almost(self, table_stats.sample_variance(values), 32.0 / 7.0)

    def test_small_dataset_uses_n_minus_1(self):
        # mean 2.5, squared deviations sum to 5, n - 1 = 3
        _almost(self, table_stats.sample_variance([1, 2, 3, 4]), 5.0 / 3.0)

    def test_two_values(self):
        # mean 1.5, squared deviations sum to 0.5, n - 1 = 1.
        # The population variance would be 0.25, so this also checks n - 1.
        _almost(self, table_stats.sample_variance([1, 2]), 0.5)

    def test_constant_values_have_zero_variance(self):
        _almost(self, table_stats.sample_variance([3, 3, 3, 3]), 0.0)

    def test_shift_invariant(self):
        base = table_stats.sample_variance([1, 2, 4, 8])
        shifted = table_stats.sample_variance([101, 102, 104, 108])
        _almost(self, shifted, base)

    def test_none_is_ignored(self):
        _almost(self, table_stats.sample_variance([1, None, 2, 3]), 1.0)


class TestStandardError(unittest.TestCase):

    def test_known_dataset(self):
        # sqrt(var / n) = sqrt((32/7) / 8) = sqrt(4/7)
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        _almost(self, table_stats.standard_error(values), math.sqrt(4.0 / 7.0))

    def test_equals_sd_over_sqrt_n(self):
        values = [1, 2, 3, 4, 5, 6]
        var = table_stats.sample_variance(values)
        expected = math.sqrt(var) / math.sqrt(len(values))
        _almost(self, table_stats.standard_error(values), expected)

    def test_constant_values_have_zero_error(self):
        _almost(self, table_stats.standard_error([4, 4, 4]), 0.0)

    def test_none_is_ignored(self):
        # values become [1, 2, 3]: variance 1, n = 3 -> sqrt(1/3)
        _almost(self, table_stats.standard_error([1, None, 2, 3]),
                math.sqrt(1.0 / 3.0))


class TestWelchT(unittest.TestCase):

    def test_unequal_variances(self):
        # a: mean 3, var 2.5; b: mean 6, var 10; na = nb = 5
        # va/na = 0.5, vb/nb = 2, so se^2 = 2.5
        # t = (3 - 6) / sqrt(2.5)
        # df = 2.5^2 / (0.5^2/4 + 2^2/4) = 6.25 / 1.0625 = 100/17
        a = [1, 2, 3, 4, 5]
        b = [2, 4, 6, 8, 10]
        t, df = table_stats.welch_t(a, b)
        _almost(self, t, -3.0 / math.sqrt(2.5))
        _almost(self, df, 100.0 / 17.0)

    def test_returns_two_values(self):
        result = table_stats.welch_t([1, 2, 3], [4, 5, 9])
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_identical_samples(self):
        # t = 0. Equal sizes and variances give df = 2 * (n - 1) = 8.
        a = [1, 2, 3, 4, 5]
        t, df = table_stats.welch_t(a, list(a))
        _almost(self, t, 0.0)
        _almost(self, df, 8.0)

    def test_swapping_samples_flips_sign(self):
        a = [1, 2, 3, 4, 5]
        b = [2, 4, 6, 8, 10]
        t1, df1 = table_stats.welch_t(a, b)
        t2, df2 = table_stats.welch_t(b, a)
        _almost(self, t2, -t1)
        _almost(self, df2, df1)

    def test_df_between_min_and_sum_of_sizes(self):
        # Welch df lies between min(na, nb) - 1 and na + nb - 2.
        a = [1.0, 2.5, 3.1, 4.7]
        b = [10.2, 9.8, 11.0, 12.5, 8.9, 10.1]
        _, df = table_stats.welch_t(a, b)
        self.assertGreaterEqual(df, min(len(a), len(b)) - 1 - 1e-9)
        self.assertLessEqual(df, len(a) + len(b) - 2 + 1e-9)

    def test_none_is_ignored(self):
        clean = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        with_none = table_stats.welch_t([1, 2, None, 3, 4, 5],
                                        [2, 4, 6, None, 8, 10])
        _almost(self, with_none[0], clean[0])
        _almost(self, with_none[1], clean[1])


class TestPearson(unittest.TestCase):

    def test_perfect_positive(self):
        _almost(self, table_stats.pearson([1, 2, 3, 4], [2, 4, 6, 8]), 1.0)

    def test_perfect_negative(self):
        _almost(self, table_stats.pearson([1, 2, 3, 4], [8, 6, 4, 2]), -1.0)

    def test_known_value(self):
        # dx = -2,-1,0,1,2; dy = -1,-2,1,0,2
        # sum dx*dy = 8, sum dx^2 = 10, sum dy^2 = 10, r = 8 / 10
        x = [1, 2, 3, 4, 5]
        y = [2, 1, 4, 3, 5]
        _almost(self, table_stats.pearson(x, y), 0.8)

    def test_uncorrelated(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 6, 4, 2]
        _almost(self, table_stats.pearson(x, y), 0.0)

    def test_symmetric(self):
        x = [1.0, 3.5, 2.2, 7.9, 4.4]
        y = [2.1, 0.3, 5.5, 1.0, 3.3]
        _almost(self, table_stats.pearson(x, y),
                table_stats.pearson(y, x))

    def test_invariant_to_scaling_and_shift(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 1, 4, 3, 5]
        y_transformed = [10 * v + 7 for v in y]
        _almost(self, table_stats.pearson(x, y_transformed),
                table_stats.pearson(x, y))

    def test_none_pairs_are_dropped(self):
        # Pairs (1, 2), (2, 4), (4, 8), (5, 10) remain: r = 1
        x = [1, 2, None, 4, 5]
        y = [2, 4, 6, 8, 10]
        _almost(self, table_stats.pearson(x, y), 1.0)

    def test_none_in_y_drops_pair(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 4, None, 8, 10]
        _almost(self, table_stats.pearson(x, y), 1.0)


if __name__ == "__main__":
    unittest.main()
