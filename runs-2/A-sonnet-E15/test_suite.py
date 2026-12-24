"""Tests for table_stats. DESCRIPTION.md gives the rules."""
import math
import unittest

import table_stats


class ColumnMeansTest(unittest.TestCase):
    def test_mean_of_each_column(self):
        self.assertEqual(table_stats.column_means([[1, 10], [2, 20], [6, 60]]), [3, 30])

    def test_missing_values_are_left_out(self):
        self.assertEqual(table_stats.column_means([[1, None], [None, 4], [5, 8]]), [3, 6])

    def test_zero_is_not_missing(self):
        self.assertEqual(table_stats.column_means([[0], [4]]), [2])

    def test_column_with_no_values(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]), [None, 2])

    def test_empty_table(self):
        self.assertEqual(table_stats.column_means([]), [])


class SampleVarianceTest(unittest.TestCase):
    def test_divides_by_n_minus_1(self):
        self.assertAlmostEqual(table_stats.sample_variance([2, 4, 4, 4, 5, 5, 7, 9]), 32 / 7)

    def test_missing_values_are_left_out(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 3, None, 5]), 4)

    def test_equal_values(self):
        self.assertEqual(table_stats.sample_variance([7, 7, 7]), 0)

    def test_fewer_than_two_values(self):
        for values in ([], [1], [None, 1, None]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    table_stats.sample_variance(values)


class StandardErrorTest(unittest.TestCase):
    def test_known_value(self):
        # variance 4, n = 3
        self.assertAlmostEqual(table_stats.standard_error([1, 3, 5]), 2 / math.sqrt(3))

    def test_n_does_not_count_missing_values(self):
        self.assertAlmostEqual(table_stats.standard_error([1, None, 3, 5, None]), 2 / math.sqrt(3))


class WelchTTest(unittest.TestCase):
    # A: mean 2.5, variance 5/3, n 4. B: mean 6, variance 10, n 5.
    A = [1, 2, 3, 4]
    B = [2, 4, 6, 8, 10]
    VA = (5 / 3) / 4
    VB = 10 / 5
    T = (2.5 - 6) / math.sqrt(VA + VB)
    # Welch-Satterthwaite equation, about 5.52
    DF = (VA + VB) ** 2 / (VA ** 2 / 3 + VB ** 2 / 4)

    def test_t_value(self):
        self.assertAlmostEqual(table_stats.welch_t(self.A, self.B)[0], self.T)

    def test_degrees_of_freedom(self):
        self.assertAlmostEqual(table_stats.welch_t(self.A, self.B)[1], self.DF)

    def test_swapped_samples_change_only_the_sign_of_t(self):
        t1, df1 = table_stats.welch_t(self.A, self.B)
        t2, df2 = table_stats.welch_t(self.B, self.A)
        self.assertAlmostEqual(t1, -t2)
        self.assertAlmostEqual(df1, df2)

    def test_missing_values_are_left_out(self):
        expected = table_stats.welch_t(self.A, self.B)
        actual = table_stats.welch_t([None] + self.A, self.B + [None])
        self.assertEqual(actual, expected)

    def test_sample_too_small(self):
        with self.assertRaises(ValueError):
            table_stats.welch_t([1, None], self.B)


class PearsonTest(unittest.TestCase):
    def test_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [5, 7, 9]), 1)

    def test_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [9, 7, 5]), -1)

    def test_known_value(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_pairs_with_a_missing_value_are_left_out(self):
        x = [1, 100, 2, 3, None, 4]
        y = [1, None, 3, 2, -50, 4]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)

    def test_different_lengths(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
