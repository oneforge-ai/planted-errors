"""Unit tests for table_stats. Standard library only.

Run with: python3 -m unittest test_suite
"""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_full_table(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, 4]]), [2.0, 3.0])

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[5, 6, 7]]), [5.0, 6.0, 7.0])

    def test_missing_values_are_excluded_from_mean(self):
        # Column 1 has present values [4] only, so its mean is 4.0, not 2.0.
        result = table_stats.column_means([[1, None], [3, 4]])
        self.assertEqual(result, [2.0, 4.0])

    def test_column_all_missing_gives_none(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]), [None, 2.0])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_known_value(self):
        # mean 2.5, squared deviations sum 5, divided by n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3)

    def test_constant_values_have_zero_variance(self):
        self.assertEqual(table_stats.sample_variance([7, 7, 7]), 0.0)

    def test_missing_values_are_ignored(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 2, 3]), 1.0)

    def test_fewer_than_two_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([5])

    def test_fewer_than_two_present_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([None, 5, None])

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([])


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # sqrt(sample variance / n) = sqrt((5/3) / 4)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4]), math.sqrt(5 / 12)
        )

    def test_missing_values_use_present_count(self):
        # variance 1.0 over n = 3 present values
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 2, 3]), math.sqrt(1 / 3)
        )

    def test_fewer_than_two_values_raises(self):
        with self.assertRaises(ValueError):
            table_stats.standard_error([3])


class WelchTTest(unittest.TestCase):
    def test_known_value(self):
        # means 2 and 3; both sample variances 1, so va = vb = 1/3
        # t = -1 / sqrt(2/3); df = (2/3)^2 / (2 * (1/9) / 2) = 4
        t, df = table_stats.welch_t([1, 2, 3], [2, 3, 4])
        self.assertAlmostEqual(t, -1 / math.sqrt(2 / 3))
        self.assertAlmostEqual(df, 4.0)

    def test_swapping_samples_negates_t_and_keeps_df(self):
        t1, df1 = table_stats.welch_t([1, 2, 3], [2, 3, 4])
        t2, df2 = table_stats.welch_t([2, 3, 4], [1, 2, 3])
        self.assertAlmostEqual(t2, -t1)
        self.assertAlmostEqual(df2, df1)

    def test_missing_values_are_ignored(self):
        with_missing = table_stats.welch_t([1, None, 2, 3], [2, None, 3, 4])
        without = table_stats.welch_t([1, 2, 3], [2, 3, 4])
        self.assertAlmostEqual(with_missing[0], without[0])
        self.assertAlmostEqual(with_missing[1], without[1])

    def test_identical_samples_give_zero_t(self):
        t, _ = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)

    def test_df_is_between_min_and_sum_of_sample_sizes(self):
        # Welch df lies between min(na, nb) - 1 and na + nb - 2.
        a = [1.0, 2.0, 3.0, 4.0, 5.0]
        b = [10.0, 10.0, 10.0, 12.0]
        _, df = table_stats.welch_t(a, b)
        self.assertGreaterEqual(df, min(len(a), len(b)) - 1 - 1e-9)
        self.assertLessEqual(df, len(a) + len(b) - 2 + 1e-9)


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_known_value(self):
        # sxy = 1, sxx = 2, syy = 2, r = 0.5
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 3, 2]), 0.5)

    def test_pairs_with_missing_value_are_dropped(self):
        x = [1, None, 2, 3]
        y = [1, 5, 2, 3]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
