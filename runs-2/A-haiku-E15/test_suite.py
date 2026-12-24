"""Unit tests for table_stats.py, following the rules in DESCRIPTION.md."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_simple_table(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, 4]]), [2.0, 3.0])

    def test_missing_values_are_skipped(self):
        table = [[1, None], [3, 4], [None, 8]]
        self.assertEqual(table_stats.column_means(table), [2.0, 6.0])

    def test_column_with_only_missing_values_gives_none(self):
        self.assertEqual(table_stats.column_means([[None], [None]]), [None])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, sum of squared deviations 5, divided by n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_missing_values_are_skipped(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 2, 3]), 1.0)

    def test_constant_values_have_zero_variance(self):
        self.assertEqual(table_stats.sample_variance([5, 5, 5]), 0.0)

    def test_one_value_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([1])

    def test_one_present_value_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([None, 5])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # variance 4, n = 3 -> sqrt(4 / 3)
        self.assertAlmostEqual(
            table_stats.standard_error([2, 4, 6]), math.sqrt(4 / 3)
        )

    def test_missing_values_are_not_counted(self):
        self.assertAlmostEqual(
            table_stats.standard_error([2, 4, 6, None]), math.sqrt(4 / 3)
        )

    def test_too_few_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([3])


class WelchTTest(unittest.TestCase):
    def test_t_value(self):
        # means 2 and 4, variances 1 and 4, n = 3 each
        t, _ = table_stats.welch_t([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(t, -2 * math.sqrt(3 / 5))

    def test_degrees_of_freedom_welch_satterthwaite(self):
        # df = (va + vb)^2 / (va^2/(na-1) + vb^2/(nb-1)) = (25/9) / (17/18) = 50/17
        _, df = table_stats.welch_t([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(df, 50 / 17)

    def test_equal_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)

    def test_missing_values_are_skipped(self):
        t1, df1 = table_stats.welch_t([1, None, 2, 3], [2, 4, None, 6])
        t2, df2 = table_stats.welch_t([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(t1, t2)
        self.assertAlmostEqual(df1, df2)

    def test_sample_too_small_raises(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1], [2, 3])


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [3, 2, 1]), -1.0)

    def test_known_value(self):
        # sxy = 4, sxx = 5, syy = 5 -> r = 0.8
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_pairs_with_a_missing_value_are_dropped(self):
        x = [1, 2, 3, 100]
        y = [2, 4, 6, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)

    def test_missing_in_x_drops_pair(self):
        x = [None, 1, 2, 3]
        y = [100, 2, 4, 6]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
