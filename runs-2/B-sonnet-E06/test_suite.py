"""Tests for integrate.py, written from DESCRIPTION.md.

Assumptions beyond the description:
* y(x) is piecewise linear between samples (as in the trapezoid rule), so
  mean_between is that curve's integral over [start, end] / (end - start).
* x is strictly increasing and start < end lie within the data.
* The handling of a missing y (None) is not specified. Those tests accept
  bridging the gap, leaving it out, returning None or NaN, or raising
  ValueError, and reject counting None as zero.

Not tested, because the description does not say what should happen: reversed
or empty ranges, ranges outside the data, unsorted or repeated x, mismatched
lengths, and fewer than two points.
"""
import math
import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def check(self, x, y, expected):
        self.assertAlmostEqual(integrate.trapezoid(x, y), expected)

    def test_single_interval(self):
        self.check([0, 2], [1, 3], 4)

    def test_constant_with_offset_x(self):
        self.check([10, 11, 12], [5, 5, 5], 10)

    def test_uneven_spacing(self):
        self.check([0, 1, 4, 6], [0, 2, 2, 4], 13)

    def test_negative_values(self):
        self.check([0, 1, 2], [-2, -2, -2], -4)

    def test_signed_areas_cancel(self):
        self.check([-1, 1], [-3, 3], 0)

    def test_float_values(self):
        self.check([0.0, 0.1, 0.3], [1.0, 2.0, 0.0], 0.35)

    def test_integer_data_not_truncated(self):
        self.check([0, 1], [0, 1], 0.5)

    def test_inputs_unchanged(self):
        x, y = [0, 1, 3], [2, 4, 6]
        integrate.trapezoid(x, y)
        self.assertEqual((x, y), ([0, 1, 3], [2, 4, 6]))


class MeanBetweenTests(unittest.TestCase):
    def check(self, x, y, start, end, expected):
        self.assertAlmostEqual(
            integrate.mean_between(x, y, start, end), expected)

    def test_constant(self):
        self.check([0, 1, 2], [7, 7, 7], 0, 2, 7)

    def test_linear_full_range(self):
        self.check([0, 4], [0, 8], 0, 4, 4)

    def test_weighted_by_width_not_by_sample(self):
        self.check([0, 1, 10], [0, 10, 10], 0, 10, 9.5)

    def test_bounds_on_samples(self):
        self.check([0, 1, 2, 3], [100, 2, 4, 100], 1, 2, 3)

    def test_bounds_between_samples(self):
        # y(0.5) = 1, y(1) = 2, y(2.5) = 2: area 3.75 over width 2
        self.check([0, 1, 3], [0, 2, 2], 0.5, 2.5, 1.875)

    def test_both_bounds_inside_one_interval(self):
        self.check([0, 10], [0, 10], 2, 4, 3)

    def test_negative_x(self):
        self.check([-4, -2, 0], [1, 3, 5], -3, -1, 3)

    def test_inputs_unchanged(self):
        x, y = [0, 1, 3], [2, 4, 6]
        integrate.mean_between(x, y, 0.5, 2)
        self.assertEqual((x, y), ([0, 1, 3], [2, 4, 6]))


class MissingValueTests(unittest.TestCase):
    def check_allowed(self, call, allowed):
        try:
            result = call()
        except ValueError:
            return
        if result is None or math.isnan(result):
            return
        self.assertTrue(
            any(math.isclose(result, a, abs_tol=1e-9) for a in allowed),
            f"got {result}, expected one of {allowed}, None, NaN or ValueError")

    def test_trapezoid_interior_gap(self):
        # bridged: 10; both touching intervals left out: 0; None as zero: 5
        self.check_allowed(
            lambda: integrate.trapezoid([0, 1, 2], [5, None, 5]), [10, 0])

    def test_mean_interior_gap(self):
        self.check_allowed(
            lambda: integrate.mean_between(
                [0, 1, 2, 3], [5, None, 5, 5], 0, 3), [5])

    def test_mean_gap_at_end(self):
        self.check_allowed(
            lambda: integrate.mean_between(
                [0, 1, 2], [5, 5, None], 0, 2), [5])

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2)
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [2, 0, 2], 0, 2), 1)


if __name__ == "__main__":
    unittest.main()
