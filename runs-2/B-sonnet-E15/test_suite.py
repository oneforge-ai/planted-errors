"""Tests for table_stats, written from DESCRIPTION.md.

ASSUMPTION: DESCRIPTION.md says a missing value is None but not what to do with
one. These tests assume missing values are left out (in pairs for pearson).
All such tests are in the TestMissing* classes.

Behaviour for too few values, empty input, constant columns and unequal lengths
is not described, so it is not tested.
"""
import math
import unittest

import table_stats

DATA = [2, 4, 4, 4, 5, 5, 7, 9]        # mean 5, sum of squared deviations 32
A = [1, 2, 3, 4, 5]                    # mean 3, variance 2.5
B = [2, 4, 6, 8, 10, 12]               # mean 7, variance 14
WELCH_T = -4 / math.sqrt(17 / 6)       # 2.5/5 + 14/6 = 17/6
WELCH_DF = (17 / 6) ** 2 / (0.5 ** 2 / 4 + (7 / 3) ** 2 / 5)
X = [1, 2, 3, 4, 5]
Y = [2, 4, 5, 4, 5]
R = 6 / math.sqrt(60)                  # Sxy 6, Sxx 10, Syy 6


class Base(unittest.TestCase):
    def assertClose(self, actual, expected):
        self.assertIsNotNone(actual)
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12),
            f"{actual!r} != {expected!r}")

    def assertAllClose(self, actual, expected):
        actual = list(actual)
        self.assertEqual(len(actual), len(expected), actual)
        for a, e in zip(actual, expected):
            self.assertClose(a, e)


class TestColumnMeans(Base):
    def test_means_are_by_column_not_row(self):
        self.assertAllClose(
            table_stats.column_means([[1, 10], [2, 20], [6, 60]]), [3, 30])

    def test_single_row(self):
        self.assertAllClose(table_stats.column_means([[4, -2, 0]]), [4, -2, 0])

    def test_single_column_non_integer_mean(self):
        self.assertAllClose(table_stats.column_means([[1], [2]]), [1.5])

    def test_input_not_modified(self):
        table = [[1, 2], [3, 4]]
        table_stats.column_means(table)
        self.assertEqual(table, [[1, 2], [3, 4]])


class TestSampleVariance(Base):
    def test_divides_by_n_minus_one(self):
        self.assertClose(table_stats.sample_variance(DATA), 32 / 7)

    def test_two_values(self):
        self.assertClose(table_stats.sample_variance([1, 3]), 2)

    def test_constant_values(self):
        self.assertClose(table_stats.sample_variance([3, 3, 3]), 0)

    def test_large_offset_is_numerically_stable(self):
        values = [1e9 + v for v in (4, 7, 13, 16)]
        self.assertClose(table_stats.sample_variance(values), 30)

    def test_input_not_modified(self):
        values = [3, 1, 2]
        table_stats.sample_variance(values)
        self.assertEqual(values, [3, 1, 2])


class TestStandardError(Base):
    def test_known_value(self):
        self.assertClose(table_stats.standard_error(DATA), math.sqrt(4 / 7))

    def test_two_values(self):
        self.assertClose(table_stats.standard_error([1, 3]), 1)


class TestWelchT(Base):
    def test_unequal_sizes_and_variances(self):
        t, df = table_stats.welch_t(A, B)
        self.assertClose(t, WELCH_T)
        self.assertClose(df, WELCH_DF)

    def test_swapping_samples_flips_sign_only(self):
        t, df = table_stats.welch_t(B, A)
        self.assertClose(t, -WELCH_T)
        self.assertClose(df, WELCH_DF)

    def test_identical_samples(self):
        t, df = table_stats.welch_t(A, A)
        self.assertClose(t, 0)
        self.assertClose(df, 8)


class TestPearson(Base):
    def test_known_value(self):
        self.assertClose(table_stats.pearson(X, Y), R)

    def test_perfect_positive(self):
        self.assertClose(table_stats.pearson(X, [3 * v + 7 for v in X]), 1)

    def test_perfect_negative(self):
        self.assertClose(table_stats.pearson(X, [-2 * v for v in X]), -1)

    def test_symmetric(self):
        self.assertClose(table_stats.pearson(Y, X), R)


class TestMissingSingleSample(Base):
    def test_column_means_count_only_present_values(self):
        table = [[1, None], [None, 20], [5, 40]]
        self.assertAllClose(table_stats.column_means(table), [3, 30])

    def test_zero_is_not_missing(self):
        self.assertAllClose(table_stats.column_means([[0], [None], [4]]), [2])
        self.assertClose(table_stats.sample_variance([0, None, 2]), 2)

    def test_variance(self):
        self.assertClose(
            table_stats.sample_variance([None, *DATA, None]), 32 / 7)

    def test_standard_error_uses_present_count(self):
        self.assertClose(
            table_stats.standard_error([None, *DATA, None]), math.sqrt(4 / 7))


class TestMissingTwoSamples(Base):
    def test_welch(self):
        t, df = table_stats.welch_t([None, *A], [*B, None, None])
        self.assertClose(t, WELCH_T)
        self.assertClose(df, WELCH_DF)

    def test_pearson_drops_pairs(self):
        x = [1, 2, None, 3, 4, 5, 100]
        y = [2, 4, 50, 5, 4, 5, None]
        self.assertClose(table_stats.pearson(x, y), R)


if __name__ == "__main__":
    unittest.main()
