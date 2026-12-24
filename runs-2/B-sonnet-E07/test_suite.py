"""Tests for integrate.py, written from DESCRIPTION.md.

Assumptions beyond the description:
* x is strictly increasing.
* The curve y(x) is linear between samples (as in the trapezoid rule), so
  start and end may fall between samples.
* mean = integral of the curve from start to end, divided by (end - start).

The description says a missing y is None, but not what to do with one. The
MissingY tests therefore accept several choices (bridge the gap, leave it
out, return None or NaN, or raise ValueError) and reject other results, such
as counting None as zero. Tighten them once the intended rule is known.

Not tested, because the description does not define them: unsorted or
repeated x, mismatched lengths, fewer than two points, start >= end, and a
range that extends beyond the data.
"""
import math
import unittest

import integrate


class Trapezoid(unittest.TestCase):
    def check(self, x, y, expected):
        self.assertAlmostEqual(integrate.trapezoid(x, y), expected)

    def test_single_interval(self):
        self.check([0, 2], [1, 3], 4.0)

    def test_constant_with_offset_origin(self):
        self.check([10, 11, 12, 13], [5, 5, 5, 5], 15.0)

    def test_uneven_spacing(self):
        # 1*(0+2)/2 + 3*(2+4)/2 + 0.5*(4+0)/2
        self.check([0, 1, 4, 4.5], [0, 2, 4, 0], 11.0)

    def test_negative_values_cancel(self):
        self.check([-1, 0, 1], [-2, 0, 2], 0.0)

    def test_all_negative(self):
        self.check([0, 1, 2], [-1, -3, -1], -4.0)

    def test_integer_input_not_truncated(self):
        self.check([0, 1], [0, 1], 0.5)

    def test_trapezoid_rule_not_higher_order(self):
        # y = x**2: the trapezoid rule gives 3, the exact integral is 8/3.
        self.check([0, 1, 2], [0, 1, 4], 3.0)

    def test_inputs_unchanged(self):
        x, y = [0, 1, 2], [3, 4, 5]
        integrate.trapezoid(x, y)
        self.assertEqual((x, y), ([0, 1, 2], [3, 4, 5]))


class MeanBetween(unittest.TestCase):
    # y rises to 4 at x=2, then stays flat.
    X = [0, 2, 6]
    Y = [0, 4, 4]

    def check(self, start, end, expected, x=None, y=None):
        result = integrate.mean_between(
            self.X if x is None else x, self.Y if y is None else y, start, end)
        self.assertAlmostEqual(result, expected)

    def test_whole_range_is_weighted_by_width(self):
        # Integral 20 over width 6; the plain average of y would be 8/3.
        self.check(0, 6, 10 / 3)

    def test_bounds_on_samples(self):
        self.check(0, 2, 2.0)
        self.check(2, 6, 4.0)

    def test_start_between_samples(self):
        # From (1, 2): integral 3 + 16 = 19 over width 5.
        self.check(1, 6, 3.8)

    def test_end_between_samples(self):
        self.check(0, 1, 1.0)

    def test_both_bounds_in_one_interval(self):
        self.check(0.5, 1.5, 2.0)

    def test_bounds_in_different_intervals(self):
        # From 1 to 4: integral 3 + 8 = 11 over width 3.
        self.check(1, 4, 11 / 3)

    def test_negative_coordinates(self):
        self.check(-3, -1, -2.0, x=[-4, 0], y=[-4, 0])

    def test_inputs_unchanged(self):
        x, y = list(self.X), list(self.Y)
        integrate.mean_between(x, y, 1, 4)
        self.assertEqual((x, y), (self.X, self.Y))


class MissingY(unittest.TestCase):
    def check(self, func, args, allowed):
        try:
            result = func(*args)
        except ValueError:
            return
        if result is None or math.isnan(result):
            return
        self.assertTrue(
            any(math.isclose(result, a) for a in allowed),
            f"got {result}, expected one of {allowed}")

    def test_trapezoid_interior_gap(self):
        # Bridged: 20. Gap left out: 10. None counted as zero: 15.
        self.check(integrate.trapezoid,
                   ([0, 1, 2, 3, 4], [5, 5, None, 5, 5]), [20, 10])

    def test_trapezoid_missing_ends(self):
        # Ends dropped: 10. Ends filled from neighbours: 20.
        self.check(integrate.trapezoid,
                   ([0, 1, 2, 3, 4], [None, 5, 5, 5, None]), [10, 20])

    def test_mean_of_constant_curve_with_gap(self):
        self.check(integrate.mean_between,
                   ([0, 1, 2, 3, 4], [5, 5, None, 5, 5], 0, 4), [5])

    def test_gap_outside_range_has_no_effect(self):
        # A None well outside [start, end] must not change the answer.
        result = integrate.mean_between(
            [0, 1, 2, 3, 4], [2, 2, 2, 2, None], 0, 2)
        self.assertAlmostEqual(result, 2.0)


if __name__ == "__main__":
    unittest.main()
