"""Unit tests for table_stats.py, written from DESCRIPTION.md.

Conventions used here (from DESCRIPTION.md):
  * A missing value is None.
  * sample_variance uses the sample (n - 1) denominator.
  * standard_error is sqrt(sample_variance / n).
  * welch_t returns (t, df) with Welch-Satterthwaite degrees of freedom.
  * pearson is the Pearson product-moment correlation.

Assumption (not stated in DESCRIPTION.md): None entries are skipped.
column_means and sample_variance/standard_error ignore None values; welch_t
ignores None values in each sample; pearson drops any pair where either
value is None (pairwise deletion). The tests for None handling encode this.
"""

import math
import unittest

import table_stats


class TestColumnMeans(unittest.TestCase):

    def test_simple_table(self):
        self.assertEqual(table_stats.column_means([[1, 2], [3, 4]]), [2.0, 3.0])

    def test_single_row(self):
        self.assertEqual(table_stats.column_means([[7, -3, 0.5]]), [7.0, -3.0, 0.5])

    def test_three_rows(self):
        result = table_stats.column_means([[1, 10], [2, 20], [6, 30]])
        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 3.0)
        self.assertAlmostEqual(result[1], 20.0)

    def test_none_is_skipped_per_column(self):
        # Column 0: (1 + 3 + 5) / 3 = 3. Column 1: (4 + 6) / 2 = 5.
        result = table_stats.column_means([[1, None], [3, 4], [5, 6]])
        self.assertAlmostEqual(result[0], 3.0)
        self.assertAlmostEqual(result[1], 5.0)

    def test_negative_and_fractional_values(self):
        result = table_stats.column_means([[-1.5], [0.5], [1.0]])
        self.assertAlmostEqual(result[0], 0.0)


class TestSampleVariance(unittest.TestCase):

    def test_one_two_three_four_five(self):
        # Mean 3; squared deviations 4+1+0+1+4 = 10; 10 / (5 - 1) = 2.5
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4, 5]), 2.5)

    def test_two_values(self):
        # Mean 2; squared deviations 1 + 1 = 2; 2 / 1 = 2
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2.0)

    def test_constant_values_have_zero_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance([4, 4, 4, 4]), 0.0)

    def test_shift_invariance(self):
        base = table_stats.sample_variance([1, 2, 3, 4, 5])
        shifted = table_stats.sample_variance([101, 102, 103, 104, 105])
        self.assertAlmostEqual(base, shifted)

    def test_scaling(self):
        # Scaling values by c scales the variance by c**2.
        base = table_stats.sample_variance([1, 2, 3, 4, 5])
        scaled = table_stats.sample_variance([2, 4, 6, 8, 10])
        self.assertAlmostEqual(scaled, 4 * base)

    def test_none_is_skipped(self):
        # Equivalent to [1, 2, 3, 4, 5].
        self.assertAlmostEqual(
            table_stats.sample_variance([1, None, 2, 3, 4, 5]), 2.5
        )


class TestStandardError(unittest.TestCase):

    def test_one_to_five(self):
        # sqrt(2.5 / 5) = sqrt(0.5)
        self.assertAlmostEqual(
            table_stats.standard_error([1, 2, 3, 4, 5]), math.sqrt(0.5)
        )

    def test_two_values(self):
        # Variance of [1, 3] is 2; sqrt(2 / 2) = 1
        self.assertAlmostEqual(table_stats.standard_error([1, 3]), 1.0)

    def test_constant_values(self):
        self.assertAlmostEqual(table_stats.standard_error([7, 7, 7]), 0.0)

    def test_none_is_skipped(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 2, 3, 4, 5]), math.sqrt(0.5)
        )


class TestWelchT(unittest.TestCase):

    def test_returns_pair(self):
        result = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_unequal_variances(self):
        # a: mean 3, var 2.5, n 5. b: mean 6, var 10, n 5.
        # se^2 = 2.5/5 + 10/5 = 2.5; t = (3 - 6) / sqrt(2.5)
        # df = 2.5**2 / ((0.5**2)/4 + (2**2)/4) = 6.25 / 1.0625
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        self.assertAlmostEqual(t, -3 / math.sqrt(2.5), places=9)
        self.assertAlmostEqual(df, 6.25 / 1.0625, places=9)

    def test_equal_variances_and_sizes_give_pooled_df(self):
        # Same variance and size: df = n1 + n2 - 2 = 8; t = (3 - 5) / sqrt(1) = -2
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [3, 4, 5, 6, 7])
        self.assertAlmostEqual(t, -2.0, places=9)
        self.assertAlmostEqual(df, 8.0, places=9)

    def test_sign_follows_first_mean(self):
        t_ab, _ = table_stats.welch_t([1, 2, 3, 4, 5], [3, 4, 5, 6, 7])
        t_ba, _ = table_stats.welch_t([3, 4, 5, 6, 7], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(t_ab, -t_ba, places=9)

    def test_swapping_samples_keeps_df(self):
        _, df_ab = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        _, df_ba = table_stats.welch_t([2, 4, 6, 8, 10], [1, 2, 3, 4, 5])
        self.assertAlmostEqual(df_ab, df_ba, places=9)

    def test_none_is_skipped(self):
        # Same as the first unequal-variance case.
        t, df = table_stats.welch_t([1, None, 2, 3, 4, 5], [2, 4, None, 6, 8, 10])
        self.assertAlmostEqual(t, -3 / math.sqrt(2.5), places=9)
        self.assertAlmostEqual(df, 6.25 / 1.0625, places=9)


class TestPearson(unittest.TestCase):

    def test_perfect_positive(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]), 1.0
        )

    def test_perfect_negative(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4, 5], [10, 8, 6, 4, 2]), -1.0
        )

    def test_hand_computed_value(self):
        # dx = [-1, 0, 1], dy = [-1, 1, 0]; sum dx*dy = 1;
        # sxx = 2, syy = 2; r = 1 / 2
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 3, 2]), 0.5)

    def test_invariant_to_affine_transform(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 1, 4, 3, 7]
        r = table_stats.pearson(x, y)
        r_transformed = table_stats.pearson(
            [10 * v - 3 for v in x], [0.5 * v + 100 for v in y]
        )
        self.assertAlmostEqual(r, r_transformed, places=9)

    def test_symmetric(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 1, 4, 3, 7]
        self.assertAlmostEqual(
            table_stats.pearson(x, y), table_stats.pearson(y, x), places=9
        )

    def test_result_in_range(self):
        r = table_stats.pearson([1, 4, 2, 8, 5], [3, 1, 7, 2, 9])
        self.assertGreaterEqual(r, -1.0 - 1e-12)
        self.assertLessEqual(r, 1.0 + 1e-12)

    def test_none_pair_is_dropped(self):
        # The pair at index 2 contains None and is dropped.
        # Remaining x = [1, 2, 4], y = [2, 4, 8], which is perfectly linear.
        r = table_stats.pearson([1, 2, None, 4], [2, 4, 100, 8])
        self.assertAlmostEqual(r, 1.0)


if __name__ == "__main__":
    unittest.main()
