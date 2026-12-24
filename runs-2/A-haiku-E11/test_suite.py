"""Unit tests for table_stats, written from DESCRIPTION.md.

A missing value is None and is ignored by every function.
"""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_means_of_each_column(self):
        # The table is a list of rows, so columns are read across rows.
        table = [[1, 2], [3, 4], [5, 6]]
        self.assertEqual(table_stats.column_means(table), [3.0, 4.0])

    def test_none_is_ignored(self):
        table = [[1, None], [3, 4]]
        self.assertEqual(table_stats.column_means(table), [2.0, 4.0])

    def test_column_of_only_none_gives_none(self):
        table = [[1, None], [3, None]]
        self.assertEqual(table_stats.column_means(table), [2.0, None])

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[7, 8, 9]]), [7.0, 8.0, 9.0])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, squared deviations sum to 5, divided by n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([5, 5, 5]), 0.0)

    def test_none_is_ignored(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 2, 3]),
            table_stats.sample_variance([1, 2, 3]),
        )

    def test_fewer_than_two_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([4])
        with self.assertRaises(ValueError):
            table_stats.sample_variance([4, None])
        with self.assertRaises(ValueError):
            table_stats.sample_variance([])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        expected = math.sqrt((5 / 3) / 4)
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]), expected)

    def test_none_is_not_counted(self):
        # Same as [1, 2, 3]: variance 1.0, n = 3.
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 2, 3]), math.sqrt(1 / 3)
        )

    def test_fewer_than_two_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([4])


class WelchTTest(unittest.TestCase):
    def test_known_value(self):
        # a: mean 3, var 2.5, n 5; b: mean 6, var 10, n 5
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        va, vb = 2.5 / 5, 10 / 5
        self.assertAlmostEqual(t, (3 - 6) / math.sqrt(va + vb))
        expected_df = (va + vb) ** 2 / (va**2 / 4 + vb**2 / 4)
        self.assertAlmostEqual(df, expected_df)
        self.assertAlmostEqual(df, 6.25 / 1.0625)

    def test_identical_samples(self):
        t, df = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)
        self.assertAlmostEqual(df, 4.0)

    def test_sign_follows_first_mean(self):
        t_ab, _ = table_stats.welch_t([10, 11, 12], [1, 2, 3])
        t_ba, _ = table_stats.welch_t([1, 2, 3], [10, 11, 12])
        self.assertGreater(t_ab, 0)
        self.assertAlmostEqual(t_ab, -t_ba)

    def test_none_is_ignored(self):
        with_none = table_stats.welch_t([1, None, 2, 3, 4], [2, 4, None, 6, 8])
        without = table_stats.welch_t([1, 2, 3, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(with_none[0], without[0])
        self.assertAlmostEqual(with_none[1], without[1])


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_known_value(self):
        # sxy = 8, sxx = 10, syy = 10
        r = table_stats.pearson([1, 2, 3, 4, 5], [2, 1, 4, 3, 5])
        self.assertAlmostEqual(r, 0.8)

    def test_pairs_with_none_are_dropped(self):
        x = [1, 2, None, 4]
        y = [2, 4, 6, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)

    def test_none_in_either_column_drops_the_pair(self):
        x = [1, 2, 3, 4, 5, None]
        y = [2, 1, 4, 3, 5, 9]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)

    def test_different_lengths_raise(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
