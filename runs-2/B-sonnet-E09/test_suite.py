"""Tests for integrate.py, written from DESCRIPTION.md.

Assumptions beyond the description:
* The curve y(x) is linear between samples (as the trapezoid rule implies), so
  start and end may fall between samples.
* The mean is the integral over [start, end] divided by (end - start), not the
  average of the samples.
* x is in increasing order.

The description says a missing y is None, but not what to do with one. The
missing-value tests therefore accept bridging the gap, leaving it out,
returning None or NaN, or raising ValueError or TypeError. They are meant to
catch a missing value being counted as zero.

Not tested, because the description does not define them: unsorted or repeated
x, unequal lengths, empty or single-point input, start >= end, and limits
outside the range of x.
"""
import math
import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def test_one_interval(self):
        self.assertAlmostEqual(integrate.trapezoid([1, 3], [2, 6]), 8.0)

    def test_several_intervals(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [0, 1, 4, 9]), 9.5)

    def test_uneven_spacing(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 5], [2, 4, 0]), 11.0)

    def test_fractional_area_from_integers(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1], [0, 1]), 0.5)

    def test_float_and_negative_x(self):
        self.assertAlmostEqual(
            integrate.trapezoid([-1.5, -0.5, 0.5], [1.0, 2.0, 1.0]), 3.0)

    def test_negative_area_is_signed(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-3, -3]), -6.0)
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-1, 1]), 0.0)

    def test_inputs_not_modified(self):
        x, y = [0, 1, 2], [1, 2, 3]
        integrate.trapezoid(x, y)
        self.assertEqual((x, y), ([0, 1, 2], [1, 2, 3]))


class MeanBetweenTests(unittest.TestCase):
    x = [0, 1, 3, 7]
    y = [1, 3, 7, 15]  # y = 2x + 1

    def check(self, start, end, expected, x=None, y=None):
        result = integrate.mean_between(
            self.x if x is None else x, self.y if y is None else y,
            start, end)
        self.assertAlmostEqual(result, expected)

    def test_whole_range(self):
        self.check(0, 7, 8.0)

    def test_limits_on_samples(self):
        self.check(1, 3, 5.0)

    def test_limits_between_samples(self):
        self.check(0.5, 5, 6.5)

    def test_both_limits_in_one_interval(self):
        self.check(4, 6, 11.0)

    def test_only_start_between_samples(self):
        self.check(2, 7, 10.0)

    def test_only_end_between_samples(self):
        self.check(0, 2, 3.0)

    def test_weighted_by_width_not_sample_count(self):
        # Area 1 + 9 over width 10; the plain average of y is 2/3.
        self.check(0, 10, 1.0, x=[0, 1, 10], y=[0, 2, 0])

    def test_peak_inside_range(self):
        self.check(0.5, 1.5, 1.5, x=[0, 1, 2], y=[0, 2, 0])

    def test_inputs_not_modified(self):
        x, y = list(self.x), list(self.y)
        integrate.mean_between(x, y, 0.5, 5)
        self.assertEqual((x, y), (self.x, self.y))


class MissingValueTests(unittest.TestCase):
    x = [0, 1, 2, 3, 4]
    y = [2, 2, None, 2, 2]

    def outcome(self, function, *args):
        """Return the result, or None if the function declines to give one."""
        try:
            result = function(*args)
        except (ValueError, TypeError):
            return None
        if result is not None and math.isnan(result):
            return None
        return result

    def test_trapezoid_does_not_count_missing_as_zero(self):
        result = self.outcome(integrate.trapezoid, self.x, self.y)
        if result is not None:
            # Bridging gives 8, leaving out both adjacent intervals gives 4,
            # and counting the missing value as zero gives 6.
            self.assertNotAlmostEqual(result, 6.0)

    def test_mean_of_constant_curve_with_gap(self):
        result = self.outcome(
            integrate.mean_between, self.x, self.y, 0, 4)
        if result is not None:
            self.assertAlmostEqual(result, 2.0)

    def test_gap_outside_range_has_no_effect(self):
        result = integrate.mean_between([0, 1, 2, 3], [4, 4, 4, None], 0, 1)
        self.assertAlmostEqual(result, 4.0)


if __name__ == "__main__":
    unittest.main()
