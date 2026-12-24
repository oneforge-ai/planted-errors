"""Unit tests for integrate.py, based on DESCRIPTION.md.

Covered functions:
    trapezoid(x, y)                   -- trapezoid-rule integral of y over x
    mean_between(x, y, start, end)    -- mean of the curve y(x) between start and end

Only the standard library and unittest are used.
Run from this folder with:  python -m unittest -v test_suite
"""

import unittest

import integrate


def linspace(a, b, n):
    """Return n evenly spaced floats from a to b inclusive (stdlib only)."""
    if n == 1:
        return [float(a)]
    step = (b - a) / (n - 1)
    return [a + i * step for i in range(n)]


class TestTrapezoid(unittest.TestCase):

    def test_constant_function(self):
        # Integral of 1 over [0, 2] is 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [1, 1, 1]), 2.0)

    def test_linear_function_is_exact(self):
        # Integral of y = x over [0, 2] is 2; trapezoid is exact for linear y.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_hand_computed_nonuniform_grid(self):
        # Segments: [0, 0.5] with mean height (0 + 0.25)/2,
        #           [0.5, 1] with mean height (0.25 + 1)/2.
        # 0.5 * 0.125 + 0.5 * 0.625 = 0.375
        x = [0.0, 0.5, 1.0]
        y = [0.0, 0.25, 1.0]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 0.375)

    def test_uniform_grid_offset_interval(self):
        # Integral of y = 3 over [-1, 4] is 15.
        x = [-1.0, 0.0, 1.0, 2.0, 3.0, 4.0]
        y = [3.0] * len(x)
        self.assertAlmostEqual(integrate.trapezoid(x, y), 15.0)

    def test_quadratic_converges_on_fine_grid(self):
        # Integral of x^2 over [0, 1] is 1/3.
        x = linspace(0.0, 1.0, 10001)
        y = [xi * xi for xi in x]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 1.0 / 3.0, places=6)

    def test_single_point_gives_zero(self):
        # No interval to integrate over.
        self.assertAlmostEqual(integrate.trapezoid([2.0], [5.0]), 0.0)

    def test_two_points(self):
        # One trapezoid: width 3, mean height (2 + 4) / 2 = 3, area 9.
        self.assertAlmostEqual(integrate.trapezoid([1.0, 4.0], [2.0, 4.0]), 9.0)

    def test_reversed_x_gives_signed_result(self):
        # Integrating over x from 1 down to 0 reverses the sign of the integral
        # of 1 over [0, 1] (which is 1).
        self.assertAlmostEqual(integrate.trapezoid([1.0, 0.0], [1.0, 1.0]), -1.0)

    def test_negative_y_gives_negative_area(self):
        # Integral of -2 over [0, 3] is -6.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 3], [-2, -2, -2, -2]), -6.0)

    def test_returns_number(self):
        result = integrate.trapezoid([0, 1], [0, 1])
        self.assertIsInstance(result, (int, float))


class TestMeanBetween(unittest.TestCase):

    def test_constant_curve(self):
        # Mean of constant 3 over any sub-interval is 3.
        x = [0.0, 1.0, 2.0, 3.0, 4.0]
        y = [3.0] * len(x)
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.0, 4.0), 3.0)
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.5, 2.25), 3.0)

    def test_linear_over_full_range(self):
        # Mean of y = x over [0, 2] is 1.
        x = [0.0, 1.0, 2.0]
        y = [0.0, 1.0, 2.0]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.0, 2.0), 1.0)

    def test_subinterval_on_grid_points(self):
        # Mean of y = x over [1, 3] is 2.
        x = [0.0, 1.0, 2.0, 3.0, 4.0]
        y = [0.0, 1.0, 2.0, 3.0, 4.0]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1.0, 3.0), 2.0)

    def test_subinterval_with_endpoints_between_grid_points(self):
        # Mean of y = x over [0.5, 2.5] is 1.5. Endpoints fall between samples,
        # so the curve must be interpolated at start and end.
        x = [0.0, 1.0, 2.0, 3.0]
        y = [0.0, 1.0, 2.0, 3.0]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.5, 2.5), 1.5)

    def test_quadratic_converges_on_fine_grid(self):
        # Mean of x^2 over [0, 1] is 1/3.
        x = linspace(0.0, 1.0, 10001)
        y = [xi * xi for xi in x]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.0, 1.0), 1.0 / 3.0, places=5)

    def test_negative_curve(self):
        # Mean of y = -x over [0, 4] is -2.
        x = [0.0, 1.0, 2.0, 3.0, 4.0]
        y = [-v for v in x]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.0, 4.0), -2.0)

    def test_consistent_with_trapezoid(self):
        # Mean over [start, end] times width equals the integral over that range.
        x = linspace(0.0, 2.0, 201)
        y = [xi ** 3 - xi for xi in x]
        full = integrate.trapezoid(x, y)
        mean = integrate.mean_between(x, y, 0.0, 2.0)
        self.assertAlmostEqual(mean * 2.0, full, places=9)


if __name__ == "__main__":
    unittest.main()
