"""Unit tests for table_stats.py. Run with: python3 -m unittest test_suite"""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_basic_columns(self):
        table = [[1, 10], [2, 20], [3, 30]]
        self.assertEqual(table_stats.column_means(table), [2, 20])

    def test_none_is_ignored(self):
        table = [[1, None], [3, 4], [None, 8]]
        self.assertEqual(table_stats.column_means(table), [2, 6])

    def test_all_missing_column_gives_none(self):
        table = [[1, None], [3, None]]
        self.assertEqual(table_stats.column_means(table), [2, None])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])

    def test_float_result(self):
        self.assertAlmostEqual(table_stats.column_means([[1], [2]])[0], 1.5)


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, squared deviations sum 5, n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_none_is_ignored(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 2, 3, 4, None]), 5 / 3)

    def test_constant_values_give_zero(self):
        self.assertEqual(table_stats.sample_variance([7, 7, 7]), 0)

    def test_two_values(self):
        # mean 1.5, deviations +-0.5, sum of squares 0.5, n - 1 = 1
        self.assertAlmostEqual(table_stats.sample_variance([1, 2]), 0.5)

    def test_fewer_than_two_present_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([1])
        with self.assertRaises(ValueError):
            table_stats.sample_variance([1, None])
        with self.assertRaises(ValueError):
            table_stats.sample_variance([])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # sqrt(sample variance / n) = sqrt((5/3) / 4)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4]), math.sqrt(5 / 12))

    def test_none_does_not_count_as_observation(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, None]),
            math.sqrt(5 / 12))

    def test_fewer_than_two_present_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([5, None])


class WelchTTest(unittest.TestCase):
    def test_equal_samples_give_zero_t(self):
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(t, 0)
        self.assertAlmostEqual(df, 8)

    def test_known_values(self):
        # means 2 and 5, each sample variance / n = 1/3
        t, df = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(t, -3 / math.sqrt(2 / 3))
        self.assertAlmostEqual(df, 4)

    def test_sign_follows_first_mean(self):
        t, _ = table_stats.welch_t([4, 5, 6], [1, 2, 3])
        self.assertGreater(t, 0)

    def test_none_is_ignored(self):
        with_none = table_stats.welch_t([1, 2, 3, None], [4, None, 5, 6])
        without = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(with_none[0], without[0])
        self.assertAlmostEqual(with_none[1], without[1])

    def test_unequal_sizes_and_variances(self):
        a = [1, 2, 3, 4]          # mean 2.5, var 5/3
        b = [10, 12]              # mean 11, var 2
        t, df = table_stats.welch_t(a, b)
        va, vb = (5 / 3) / 4, 2 / 2
        self.assertAlmostEqual(t, (2.5 - 11) / math.sqrt(va + vb))
        self.assertAlmostEqual(
            df, (va + vb) ** 2 / (va ** 2 / 3 + vb ** 2 / 1))

    def test_too_few_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1], [2, 3, 4])


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1)

    def test_known_value(self):
        # sxy = 8, sxx = 10, syy = 10
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]), 0.8)

    def test_pairs_with_missing_value_are_dropped_together(self):
        # Row 1 has a missing x. Its y must be dropped too.
        # Complete pairs: (5, 1), (2, 5), (8, 2).
        x = [None, 5, 2, 8]
        y = [1, 1, 5, 2]
        expected = -9 / math.sqrt(156)
        self.assertAlmostEqual(table_stats.pearson(x, y), expected)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
