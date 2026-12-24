"""Tests for table_stats, written from the rules in DESCRIPTION.md."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_means_of_columns(self):
        table = [[1, 10], [2, 20], [6, 60]]
        self.assertEqual(table_stats.column_means(table), [3, 30])

    def test_missing_values_are_skipped(self):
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
    def test_known_value(self):
        # Mean 5, sum of squares 32, divisor n - 1 = 7.
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(table_stats.sample_variance(values), 32 / 7)

    def test_two_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertEqual(table_stats.sample_variance([4, 4, 4]), 0)

    def test_missing_values_are_skipped(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([None, 1, None, 3]), 2)

    def test_fewer_than_two_values(self):
        for values in ([], [1], [None, None], [1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        values = [2, 4, 4, 4, 5, 5, 7, 9]
        self.assertAlmostEqual(
            table_stats.standard_error(values), math.sqrt(4 / 7))

    def test_missing_values_do_not_count_in_n(self):
        # Variance 2, n = 2.
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 3, None]), 1)

    def test_fewer_than_two_values(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([1, None])


class WelchTTest(unittest.TestCase):
    # Means 2.5 and 6. Sample variances 5/3 and 10.
    # Squared standard errors 5/12 and 2.
    A = [1, 2, 3, 4]
    B = [2, 4, 6, 8, 10]
    T = -3.5 / math.sqrt(29 / 12)
    DF = 2523 / 457

    def check(self, result, t, df):
        self.assertAlmostEqual(result[0], t)
        self.assertAlmostEqual(result[1], df)

    def test_t_value(self):
        self.assertAlmostEqual(table_stats.welch_t(self.A, self.B)[0], self.T)

    def test_degrees_of_freedom(self):
        # The sample sizes differ, so a wrong variance divisor changes df.
        self.assertAlmostEqual(table_stats.welch_t(self.A, self.B)[1], self.DF)

    def test_swapped_samples_change_the_sign(self):
        t, df = table_stats.welch_t(self.A, self.B)
        self.check(table_stats.welch_t(self.B, self.A), -t, df)

    def test_missing_values_are_skipped(self):
        a = [None] + self.A
        b = self.B + [None, None]
        self.check(table_stats.welch_t(a, b),
                   *table_stats.welch_t(self.A, self.B))

    def test_sample_too_small(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1, None], self.B)


class PearsonTest(unittest.TestCase):
    def test_known_value(self):
        # sxy = 6, sxx = 10, syy = 6.
        r = table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        self.assertAlmostEqual(r, 6 / math.sqrt(60))

    def test_perfect_correlation(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 5, 7]), 1)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [7, 5, 3]), -1)

    def test_missing_values_are_removed_in_pairs(self):
        x = [1, None, 2, 3, 100]
        y = [2, 50, 4, 6, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
