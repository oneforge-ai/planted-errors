"""Unit tests for integrate.py, based on DESCRIPTION.md.

Functions under test:
    trapezoid(x, y)               integrate y over x with the trapezoid rule
    mean_between(x, y, start, end) mean of the curve y(x) between start and end

A missing y is represented as None.
"""

import unittest

import integrate


class TestTrapezoid(unittest.TestCase):

    def test_constant_function(self):
        # Integral of 1 over [0, 4] is 4.
        x = [0, 1, 2, 3, 4]
        y = [1, 1, 1, 1, 1]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 4.0)

    def test_linear_function_is_exact(self):
        # Integral of y = 2x over [0, 3] is 9; the trapezoid rule is exact for linear y.
        x = [0, 1, 2, 3]
        y = [2 * v for v in x]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 9.0)

    def test_quadratic_known_value(self):
        # x = [0, 0.5, 1], y = x^2: (0.5/2) * (0 + 2*0.25 + 1) = 0.375.
        x = [0.0, 0.5, 1.0]
        y = [v * v for v in x]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 0.375)

    def test_non_uniform_spacing(self):
        # Constant y = 1 over x = [0, 1, 3] gives the width of the interval, 3.
        x = [0, 1, 3]
        y = [1, 1, 1]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 3.0)

    def test_non_uniform_linear(self):
        # y = x over x = [0, 2, 3]: area = 2 + 2.5 = 4.5 (exact for linear y).
        x = [0, 2, 3]
        y = [0, 2, 3]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 4.5)

    def test_decreasing_x_gives_negative_area(self):
        # Integrating over x = [1, 0] with y = 1 gives -1 (standard signed convention).
        self.assertAlmostEqual(integrate.trapezoid([1, 0], [1, 1]), -1.0)

    def test_negative_y(self):
        # y = -3 constant over [0, 2] gives -6.
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-3, -3]), -6.0)

    def test_single_point_has_zero_area(self):
        self.assertAlmostEqual(integrate.trapezoid([5], [7]), 0.0)

    def test_missing_y_is_none(self):
        # Per DESCRIPTION.md, a missing y is None. Assumed behaviour: the
        # result is None rather than a number.
        self.assertIsNone(integrate.trapezoid([0, 1, 2], None))


class TestMeanBetween(unittest.TestCase):

    def test_constant_curve(self):
        x = [0, 1, 2, 3, 4]
        y = [2, 2, 2, 2, 2]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 2.0)

    def test_linear_curve_sub_interval(self):
        # y = 2x on the grid 0..4. Mean over [1, 3] is (1/2) * integral = 4.
        x = [0, 1, 2, 3, 4]
        y = [2 * v for v in x]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 4.0)

    def test_full_range_matches_trapezoid_average(self):
        # Mean over the full range equals trapezoid(x, y) / (x[-1] - x[0]).
        x = [0.0, 0.5, 1.0, 1.5, 2.0]
        y = [v * v for v in x]
        expected = integrate.trapezoid(x, y) / (x[-1] - x[0])
        self.assertAlmostEqual(integrate.mean_between(x, y, x[0], x[-1]), expected)

    def test_linear_over_full_range(self):
        # y = x on [0, 2] has mean 1.
        x = [0, 0.5, 1, 1.5, 2]
        y = list(x)
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 2), 1.0)

    def test_negative_values(self):
        x = [0, 1, 2]
        y = [-1, -1, -1]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 2), -1.0)

    def test_missing_y_is_none(self):
        # Per DESCRIPTION.md, a missing y is None. Assumed behaviour: the
        # result is None rather than a number.
        self.assertIsNone(integrate.mean_between([0, 1, 2], None, 0, 2))


if __name__ == "__main__":
    unittest.main()
