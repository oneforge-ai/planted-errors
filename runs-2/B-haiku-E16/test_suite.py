"""Unit tests for table_stats.py, written from DESCRIPTION.md.

Expected values were worked out by hand from the textbook formulas:
  sample variance  = sum((x - mean)^2) / (n - 1)
  standard error   = sqrt(sample_variance / n)
  Welch t          = (mean_a - mean_b) / sqrt(va/na + vb/nb)
  Welch df         = (va/na + vb/nb)^2 / ((va/na)^2/(na-1) + (vb/nb)^2/(nb-1))
  Pearson r        = cov(x, y) / (sd_x * sd_y)

A missing value is None. Where a function takes several values, None entries
are treated as missing and left out of the calculation.
"""

import math
import unittest

import table_stats


class TestColumnMeans(unittest.TestCase):
    def test_simple_table(self):
        table = [[1, 2], [3, 4]]
        result = table_stats.column_means(table)
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 2.0)
        self.assertAlmostEqual(result[1], 3.0)

    def test_single_row(self):
        result = table_stats.column_means([[5, -7, 0.5]])
        self.assertAlmostEqual(result[0], 5.0)
        self.assertAlmostEqual(result[1], -7.0)
        self.assertAlmostEqual(result[2], 0.5)

    def test_float_values(self):
        result = table_stats.column_means([[1.5, 10.0], [2.5, 20.0], [3.5, 30.0]])
        self.assertAlmostEqual(result[0], 2.5)
        self.assertAlmostEqual(result[1], 20.0)

    def test_missing_values_are_skipped(self):
        table = [[1, None], [3, 4], [None, 8]]
        result = table_stats.column_means(table)
        # Column 0 has observed values 1 and 3; column 1 has 4 and 8.
        self.assertAlmostEqual(result[0], 2.0)
        self.assertAlmostEqual(result[1], 6.0)


class TestSampleVariance(unittest.TestCase):
    def test_known_value(self):
        # mean 3, squared deviations 4+1+0+1+4 = 10, divided by n-1 = 4
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4, 5]), 2.5)

    def test_uses_n_minus_one(self):
        # mean 1, squared deviations 1+1 = 2, divided by n-1 = 1
        self.assertAlmostEqual(table_stats.sample_variance([0, 2]), 2.0)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([4, 4, 4, 4]), 0.0)

    def test_shift_invariant(self):
        base = table_stats.sample_variance([1, 2, 3, 4, 5])
        shifted = table_stats.sample_variance([101, 102, 103, 104, 105])
        self.assertAlmostEqual(base, shifted)

    def test_missing_values_are_skipped(self):
        # Observed values 1 and 3: mean 2, squared deviations 1+1, n-1 = 1
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 3]), 2.0)


class TestStandardError(unittest.TestCase):
    def test_known_value(self):
        # sqrt(2.5 / 5) = sqrt(0.5)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, 5]), math.sqrt(0.5)
        )

    def test_constant_values_have_zero_error(self):
        self.assertAlmostEqual(table_stats.standard_error([7, 7, 7]), 0.0)

    def test_shrinks_with_more_data(self):
        # Repeating the same data four times gives more observations with a
        # similar spread, so the standard error should go down.
        small = table_stats.standard_error([1, 2, 3, 4, 5])
        large = table_stats.standard_error([1, 2, 3, 4, 5] * 4)
        self.assertLess(large, small)

    def test_missing_values_are_skipped(self):
        # Observed values 1 and 3: sample variance 2, n = 2, sqrt(2/2) = 1
        self.assertAlmostEqual(table_stats.standard_error([1, None, 3]), 1.0)


class TestWelchT(unittest.TestCase):
    def test_equal_variance_and_size(self):
        # means 3 and 5, each sample variance 2.5, n = 5 each
        # se^2 = 0.5 + 0.5 = 1, t = -2 / 1 = -2
        # df = 1 / (0.25/4 + 0.25/4) = 8
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [3, 4, 5, 6, 7])
        self.assertAlmostEqual(t, -2.0)
        self.assertAlmostEqual(df, 8.0)

    def test_unequal_size_and_variance(self):
        # a = [1,2,3]: mean 2, var 1.   b = [1..9]: mean 5, var 7.5
        # va/na = 1/3, vb/nb = 5/6, sum = 7/6
        # t = -3 / sqrt(7/6) = -3 * sqrt(6/7)
        # df = (7/6)^2 / ((1/3)^2/2 + (5/6)^2/8) = 392/41
        t, df = table_stats.welch_t([1, 2, 3], [1, 2, 3, 4, 5, 6, 7, 8, 9])
        self.assertAlmostEqual(t, -3.0 * math.sqrt(6.0 / 7.0), places=9)
        self.assertAlmostEqual(df, 392.0 / 41.0, places=9)

    def test_returns_pair(self):
        result = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertEqual(len(result), 2)

    def test_sign_flips_when_samples_swap(self):
        a = [1, 2, 3, 4, 5]
        b = [3, 4, 5, 6, 7]
        t_ab, df_ab = table_stats.welch_t(a, b)
        t_ba, df_ba = table_stats.welch_t(b, a)
        self.assertAlmostEqual(t_ab, -t_ba)
        self.assertAlmostEqual(df_ab, df_ba)

    def test_identical_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3, 4], [1, 2, 3, 4])
        self.assertAlmostEqual(t, 0.0)

    def test_missing_values_are_skipped(self):
        # Observed a = [1, 3] (mean 2, var 2), b = [3, 4, 5, 6, 7] (mean 5, var 2.5)
        # Compare against the same call with the None removed.
        with_none = table_stats.welch_t([1, None, 3], [3, 4, 5, 6, 7])
        without_none = table_stats.welch_t([1, 3], [3, 4, 5, 6, 7])
        self.assertAlmostEqual(with_none[0], without_none[0])
        self.assertAlmostEqual(with_none[1], without_none[1])


class TestPearson(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_known_value(self):
        # x mean 2.5, y mean 2.5; sum of cross products 4;
        # sum of squares 5 for each; r = 4 / 5
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8
        )

    def test_symmetric(self):
        x = [1, 2, 3, 4]
        y = [1, 3, 2, 4]
        self.assertAlmostEqual(
            table_stats.pearson(x, y), table_stats.pearson(y, x)
        )

    def test_invariant_to_positive_scaling_and_shift(self):
        x = [1, 2, 3, 4]
        y = [1, 3, 2, 4]
        base = table_stats.pearson(x, y)
        transformed = table_stats.pearson(
            [10 * v + 5 for v in x], [0.5 * v - 3 for v in y]
        )
        self.assertAlmostEqual(base, transformed)

    def test_missing_pairs_are_dropped(self):
        # Pair at index 2 has a missing x, so it is dropped.
        # Remaining pairs: (1,2), (2,4), (4,8), which lie on y = 2x.
        result = table_stats.pearson([1, 2, None, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(result, 1.0)


if __name__ == "__main__":
    unittest.main()
