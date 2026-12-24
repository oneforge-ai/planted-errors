"""Tests for table_stats.py, based on DESCRIPTION.md.

Run with:  python -m unittest test_suite -v
"""

import math
import unittest

import table_stats


class TestColumnMeans(unittest.TestCase):
    def test_simple_table(self):
        table = [[1, 2], [3, 4], [5, 6]]
        self.assertEqual(
            [round(m, 12) for m in table_stats.column_means(table)], [3.0, 4.0]
        )

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[7, -2.5]]), [7.0, -2.5])

    def test_non_integer_means(self):
        table = [[1.0], [2.0], [4.0]]
        result = table_stats.column_means(table)
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0], 7.0 / 3.0)

    def test_missing_values_are_skipped(self):
        # A missing value is None; it should not count toward a column's mean.
        table = [[1, None], [3, 4], [None, 6]]
        result = table_stats.column_means(table)
        self.assertAlmostEqual(result[0], 2.0)
        self.assertAlmostEqual(result[1], 5.0)


class TestSampleVariance(unittest.TestCase):
    def test_known_value(self):
        # mean 3, squared deviations sum to 10, n - 1 = 4
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4, 5]), 2.5)

    def test_uses_n_minus_one(self):
        # Population variance of [1, 3] is 1.0; sample variance is 2.0.
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2.0)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([4, 4, 4, 4]), 0.0)

    def test_shift_invariant(self):
        base = [2.0, 5.0, 7.0, 11.0]
        shifted = [v + 100.0 for v in base]
        self.assertAlmostEqual(
            table_stats.sample_variance(base),
            table_stats.sample_variance(shifted),
        )


class TestStandardError(unittest.TestCase):
    def test_known_value(self):
        # sqrt(sample_variance / n) = sqrt(2.5 / 5) = sqrt(0.5)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, 5]), math.sqrt(0.5)
        )

    def test_constant_values_have_zero_error(self):
        self.assertAlmostEqual(table_stats.standard_error([3, 3, 3]), 0.0)

    def test_consistent_with_sample_variance(self):
        values = [1.5, 2.0, 8.0, 4.25, 3.0]
        expected = math.sqrt(table_stats.sample_variance(values) / len(values))
        self.assertAlmostEqual(table_stats.standard_error(values), expected)


class TestWelchT(unittest.TestCase):
    def setUp(self):
        self.a = [1, 2, 3, 4, 5]
        self.b = [2, 4, 6, 8, 10]

    def test_returns_pair(self):
        result = table_stats.welch_t(self.a, self.b)
        self.assertEqual(len(result), 2)

    def test_known_t_and_df(self):
        # means 3 and 6, variances 2.5 and 10, n = 5 each
        # t  = (3 - 6) / sqrt(2.5/5 + 10/5) = -3 / sqrt(2.5)
        # df = 2.5^2 / ((0.5^2)/4 + (2^2)/4) = 6.25 / 1.0625
        t, df = table_stats.welch_t(self.a, self.b)
        self.assertAlmostEqual(t, -3.0 / math.sqrt(2.5))
        self.assertAlmostEqual(df, 6.25 / 1.0625)

    def test_swapping_samples_negates_t_keeps_df(self):
        t1, df1 = table_stats.welch_t(self.a, self.b)
        t2, df2 = table_stats.welch_t(self.b, self.a)
        self.assertAlmostEqual(t1, -t2)
        self.assertAlmostEqual(df1, df2)

    def test_identical_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3, 4], [1, 2, 3, 4])
        self.assertAlmostEqual(t, 0.0)

    def test_df_between_bounds(self):
        # Welch df lies between min(na, nb) - 1 and na + nb - 2.
        a = [1.0, 2.0, 3.0]
        b = [10.0, 12.0, 11.0, 9.0, 13.0, 10.5]
        _, df = table_stats.welch_t(a, b)
        self.assertGreaterEqual(df, min(len(a), len(b)) - 1 - 1e-9)
        self.assertLessEqual(df, len(a) + len(b) - 2 + 1e-9)


class TestPearson(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]), 1.0
        )

    def test_perfect_negative(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [-1, -2, -3, -4, -5]), -1.0
        )

    def test_known_partial_correlation(self):
        # dx = [-1, 0, 1], dy = [-1, 1, 0]; sum(dx*dy) = 1; sum(dx^2)=sum(dy^2)=2
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 3, 2]), 0.5)

    def test_symmetric(self):
        x = [1.0, 4.0, 2.0, 8.0]
        y = [3.0, 1.0, 7.0, 2.0]
        self.assertAlmostEqual(
            table_stats.pearson(x, y), table_stats.pearson(y, x)
        )

    def test_invariant_to_positive_scaling_and_shift(self):
        x = [1.0, 4.0, 2.0, 8.0]
        y = [3.0, 1.0, 7.0, 2.0]
        x2 = [10.0 * v + 5.0 for v in x]
        self.assertAlmostEqual(table_stats.pearson(x, y), table_stats.pearson(x2, y))


if __name__ == "__main__":
    unittest.main()
