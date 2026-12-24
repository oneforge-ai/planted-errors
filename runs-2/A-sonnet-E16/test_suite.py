"""Tests for table_stats. Expected values are worked out by hand."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_means_of_columns_not_rows(self):
        table = [[1, 10], [2, 20], [6, 60]]
        self.assertEqual(table_stats.column_means(table), [3, 30])

    def test_missing_values_are_ignored(self):
        table = [[1, None], [None, 4], [5, 8]]
        self.assertEqual(table_stats.column_means(table), [3, 6])

    def test_zero_is_not_missing(self):
        self.assertEqual(table_stats.column_means([[0], [4]]), [2])

    def test_column_with_no_values(self):
        table = [[None, 1], [None, 3]]
        self.assertEqual(table_stats.column_means(table), [None, 2])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_divides_by_n_minus_one(self):
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(table_stats.sample_variance(values), 32 / 7)

    def test_missing_values_are_ignored(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([None, 1, None, 3]), 2)

    def test_constant_values(self):
        self.assertEqual(table_stats.sample_variance([5, 5, 5]), 0)

    def test_fewer_than_two_values(self):
        for values in ([], [1], [None, None], [1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # variance 20/3, n = 4
        self.assertAlmostEqual(
            table_stats.standard_error([2, 4, 6, 8]), math.sqrt(5 / 3))

    def test_n_counts_only_present_values(self):
        self.assertAlmostEqual(
            table_stats.standard_error([2, None, 4, 6, None, 8]),
            math.sqrt(5 / 3))

    def test_one_value(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([1, None])


class WelchTTest(unittest.TestCase):
    # A: mean 3, variance 2.5, n 5.  B: mean 5, variance 20/3, n 4.
    A = [1, 2, 3, 4, 5]
    B = [2, 4, 6, 8]
    T = -2 / math.sqrt(13 / 6)
    DF = (13 / 6) ** 2 / (0.5 ** 2 / 4 + (5 / 3) ** 2 / 3)

    def check(self, result, t, df):
        self.assertAlmostEqual(result[0], t)
        self.assertAlmostEqual(result[1], df)

    def test_unequal_sizes_and_variances(self):
        self.check(table_stats.welch_t(self.A, self.B), self.T, self.DF)

    def test_swapping_samples_changes_sign(self):
        self.check(table_stats.welch_t(self.B, self.A), -self.T, self.DF)

    def test_missing_values_are_ignored(self):
        result = table_stats.welch_t(self.A + [None], [None] + self.B)
        self.check(result, self.T, self.DF)

    def test_sample_too_small(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1, None], self.B)
        with self.assertRaises(ValueError):
            table_stats.welch_t(self.A, [1])


class PearsonTest(unittest.TestCase):
    def test_known_value(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]),
            6 / math.sqrt(60))

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1)

    def test_missing_value_drops_the_whole_row(self):
        # The complete rows (1, 2), (3, 6), (4, 8) lie on y = 2x.
        self.assertAlmostEqual(
            table_stats.pearson([1, None, 3, 4], [2, 100, 6, 8]), 1)

    def test_missing_values_in_both_columns(self):
        # One None in each column, in different rows.
        # The complete rows (2, 4), (4, 8), (5, 10) lie on y = 2x.
        self.assertAlmostEqual(
            table_stats.pearson([None, 2, 3, 4, 5], [9, 4, None, 8, 10]), 1)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
