"""Unit tests for integrate.py, based on the behaviour described in DESCRIPTION.md.

Stdlib only (unittest). Run with:  python -m unittest test_suite
"""

import unittest

import integrate


class TestTrapezoid(unittest.TestCase):
    def test_single_segment(self):
        # Area of trapezoid with parallel sides 2 and 4 over width 1 is 3.
        self.assertAlmostEqual(integrate.trapezoid([0, 1], [2, 4]), 3.0)

    def test_multiple_segments_quadratic(self):
        # Segments: (0->1): (0+1)/2 = 0.5 ; (1->2): (1+4)/2 = 2.5 ; total 3.0
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 4]), 3.0)

    def test_constant_function_non_uniform_spacing(self):
        # y = 1 over [0, 3] has area 3, even with uneven x spacing.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [1, 1, 1]), 3.0)

    def test_linear_function_is_exact(self):
        # Integral of y = 2x from 0 to 5 is 25; trapezoid is exact for linear y.
        x = [0, 1, 2.5, 4, 5]
        y = [2 * xi for xi in x]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 25.0)

    def test_zero_width_interval_gives_zero(self):
        self.assertAlmostEqual(integrate.trapezoid([3, 3], [5, 7]), 0.0)

    def test_missing_y_returns_none(self):
        self.assertIsNone(integrate.trapezoid([0, 1, 2], None))


class TestMeanBetween(unittest.TestCase):
    def test_constant_curve(self):
        x = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        y = [5.0] * len(x)
        self.assertAlmostEqual(integrate.mean_between(x, y, 2, 6), 5.0)

    def test_linear_curve_mean_is_midpoint_value(self):
        # Mean of y = x over [2, 6] is 4.
        x = list(range(11))
        y = [float(xi) for xi in x]
        self.assertAlmostEqual(integrate.mean_between(x, y, 2, 6), 4.0)

    def test_whole_range(self):
        # Mean of y = x over [0, 10] is 5.
        x = list(range(11))
        y = [float(xi) for xi in x]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 10), 5.0)

    def test_subinterval_of_constant_segment(self):
        # y is 0 on [0, 4] and 10 on [4, 8]; mean over [4, 8] is 10.
        x = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        y = [0, 0, 0, 0, 10, 10, 10, 10, 10]
        self.assertAlmostEqual(integrate.mean_between(x, y, 4, 8), 10.0)

    def test_missing_y_returns_none(self):
        x = list(range(5))
        self.assertIsNone(integrate.mean_between(x, None, 1, 3))


if __name__ == "__main__":
    unittest.main()
