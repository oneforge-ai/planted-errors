"""Tests for integrate.py, written from DESCRIPTION.md.

Assumptions (the description does not state them):
* y(x) is piecewise linear between samples, matching the trapezoid rule.
* x is given in increasing order.
* The handling of a missing y (None) is unspecified. The missing-value tests
  accept: bridging the gap, leaving the gap out, returning None or NaN, or
  raising ValueError. They reject treating None as zero and TypeError.

Not tested, because no behaviour is specified: unsorted or repeated x,
unequal lengths, fewer than two points, start >= end, and a start or end
outside the data.
"""
import math
import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def check(self, x, y, expected):
        self.assertAlmostEqual(integrate.trapezoid(x, y), expected)

    def test_single_interval(self):
        self.check([0, 2], [1, 3], 4.0)

    def test_constant(self):
        self.check([1, 2, 5], [4, 4, 4], 16.0)

    def test_uneven_spacing(self):
        # 1*(0+2)/2 + 3*(2+4)/2
        self.check([0, 1, 4], [0, 2, 4], 10.0)

    def test_nonlinear_samples_use_trapezoids(self):
        # y = x**2: the trapezoid rule gives 3, the exact integral is 8/3
        self.check([0, 1, 2], [0, 1, 4], 3.0)

    def test_negative_values_are_signed(self):
        self.check([0, 1, 2], [-2, -2, -2], -4.0)
        self.check([0, 2], [-1, 1], 0.0)

    def test_negative_and_fractional_x(self):
        self.check([-1.5, -0.5, 0.0], [2, 4, 0], 4.0)

    def test_integer_input_is_not_truncated(self):
        self.check([0, 1], [0, 1], 0.5)

    def test_inputs_not_modified(self):
        x, y = [0, 1, 2], [1, 2, 3]
        integrate.trapezoid(x, y)
        self.assertEqual((x, y), ([0, 1, 2], [1, 2, 3]))


class MeanBetweenTests(unittest.TestCase):
    def check(self, x, y, start, end, expected):
        self.assertAlmostEqual(
            integrate.mean_between(x, y, start, end), expected)

    def test_constant(self):
        self.check([0, 1, 5], [7, 7, 7], 0, 5, 7.0)

    def test_is_weighted_by_width_not_by_sample(self):
        # area 1 + 9 = 10 over width 4; the plain average of y is 2
        self.check([0, 1, 4], [0, 2, 4], 0, 4, 2.5)

    def test_bounds_on_samples_exclude_outside_data(self):
        self.check([0, 1, 2, 3], [100, 2, 4, 100], 1, 2, 3.0)

    def test_bounds_between_samples_are_interpolated(self):
        self.check([0, 10], [0, 10], 2, 4, 3.0)

    def test_bounds_in_different_intervals(self):
        # area over 0.5..1 is 0.75, over 1..2 is 1.5, width 1.5
        self.check([0, 1, 3], [0, 2, 0], 0.5, 2, 1.5)

    def test_peak_inside_range(self):
        self.check([0, 1, 2], [0, 10, 0], 0.5, 1.5, 7.5)

    def test_negative_values(self):
        self.check([-2, 0, 2], [-4, 0, 4], -2, 0, -2.0)

    def test_inputs_not_modified(self):
        x, y = [0, 1, 2], [1, 2, 3]
        integrate.mean_between(x, y, 0.5, 1.5)
        self.assertEqual((x, y), ([0, 1, 2], [1, 2, 3]))


class MissingValueTests(unittest.TestCase):
    def check_missing(self, call, *allowed):
        try:
            result = call()
        except ValueError:
            return
        if result is None or math.isnan(result):
            return
        self.assertTrue(
            any(math.isclose(result, a, abs_tol=1e-9) for a in allowed),
            f"got {result!r}, expected one of {allowed}")

    def test_trapezoid_interior(self):
        # bridged: 15; both intervals touching the gap left out: 5
        self.check_missing(
            lambda: integrate.trapezoid([0, 1, 2, 3], [5, None, 5, 5]),
            15.0, 5.0)

    def test_trapezoid_at_ends(self):
        self.check_missing(
            lambda: integrate.trapezoid([0, 1, 2, 3], [None, 5, 5, None]),
            5.0)

    def test_mean_interior(self):
        self.check_missing(
            lambda: integrate.mean_between(
                [0, 1, 2, 3], [5, None, 5, 5], 0, 3),
            5.0)

    def test_mean_missing_outside_range(self):
        self.check_missing(
            lambda: integrate.mean_between(
                [0, 1, 2, 3], [None, 2, 4, None], 1, 2),
            3.0)


if __name__ == "__main__":
    unittest.main()
