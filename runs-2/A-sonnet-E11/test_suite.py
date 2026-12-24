"""Tests for table_stats, written from DESCRIPTION.md."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    """The table is a list of rows."""

    def test_more_rows_than_columns(self):
        table = [[1, 10], [2, 20], [3, 30]]
        self.assertEqual(table_stats.column_means(table), [2, 20])

    def test_more_columns_than_rows(self):
        table = [[1, 2, 3], [5, 6, 7]]
        self.assertEqual(table_stats.column_means(table), [3, 4, 5])

    def test_missing_values_are_skipped(self):
        table = [[1, None], [None, 4], [5, 8]]
        self.assertEqual(table_stats.column_means(table), [3, 6])

    def test_zero_is_not_missing(self):
        table = [[0, 0], [4, 2]]
        self.assertEqual(table_stats.column_means(table), [2, 1])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(table_stats.sample_variance(values), 32 / 7)

    def test_missing_and_zero(self):
        self.assertAlmostEqual(table_stats.sample_variance([0, None, 2]), 2)

    def test_constant_values(self):
        self.assertEqual(table_stats.sample_variance([3, 3, 3]), 0)

    def test_too_few_values(self):
        for values in ([], [1], [1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, 5]), math.sqrt(0.5))

    def test_missing_values_do_not_count_in_n(self):
        self.assertAlmostEqual(table_stats.standard_error([1, None, 3]), 1)


class WelchTTest(unittest.TestCase):
    # means 3 and 7, variances 2.5 and 14, sizes 5 and 6
    A = [1, 2, 3, 4, 5]
    B = [2, 4, 6, 8, 10, 12]
    T = -4 / math.sqrt(17 / 6)
    DF = (289 / 36) / (1 / 16 + 49 / 45)

    def check(self, a, b, t, df):
        got_t, got_df = table_stats.welch_t(a, b)
        self.assertAlmostEqual(got_t, t)
        self.assertAlmostEqual(got_df, df)

    def test_unequal_sizes_and_variances(self):
        self.check(self.A, self.B, self.T, self.DF)

    def test_swapped_samples_change_the_sign(self):
        self.check(self.B, self.A, -self.T, self.DF)

    def test_missing_values_are_skipped(self):
        self.check([None] + self.A, self.B + [None, None], self.T, self.DF)


class PearsonTest(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]),
            6 / math.sqrt(60))

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1)

    def test_pairs_with_a_missing_value_are_dropped(self):
        x = [1, None, 2, 3, 100, 4, 5]
        y = [2, 50, 4, 5, None, 4, 5]
        self.assertAlmostEqual(table_stats.pearson(x, y), 6 / math.sqrt(60))

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
