"""Tests for integrate.py, written against the rules in DESCRIPTION.md.

DESCRIPTION.md rules:
  * A missing y is None; such points are ignored.
  * trapezoid(x, y): integrate y over x with the trapezoid rule.
  * mean_between(x, y, start, end): mean of the curve y(x) between start and end.
"""

import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def test_linear_curve_is_exact(self):
        # Area under y = x from 0 to 2 is 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_constant_curve(self):
        # Area under y = 3 over [1, 4] is 9.
        self.assertAlmostEqual(integrate.trapezoid([1, 2, 4], [3, 3, 3]), 9.0)

    def test_triangle(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 0]), 1.0)

    def test_nonuniform_spacing(self):
        # Segments: [0,1] with mean height 1, then [1,3] with mean height 2.5.
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 3], [0, 2, 3]), 1.0 + 2 * 2.5
        )

    def test_negative_values_give_negative_area(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-1, -1]), -2.0)

    def test_decreasing_x_gives_signed_area(self):
        # Integrating backwards reverses the sign.
        self.assertAlmostEqual(integrate.trapezoid([2, 0], [1, 1]), -2.0)

    def test_missing_points_are_skipped(self):
        # Points (0,0), (2,2), (3,4) remain; area = 2 + 3 = 5.
        x = [0, 1, 2, 3]
        y = [0, None, 2, 4]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 5.0)

    def test_missing_first_and_last_points(self):
        x = [0, 1, 2, 3]
        # Only (1,1) and (2,1) remain; area = 1.
        y = [None, 1, 1, None]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 1.0)

    def test_fewer_than_two_points_gives_zero(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([1], [5]), 0.0)
        self.assertEqual(integrate.trapezoid([1, 2], [None, 5]), 0.0)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1, 2], [0, 1])

    def test_returns_float(self):
        self.assertIsInstance(integrate.trapezoid([0, 1], [1, 1]), float)


class MeanBetweenTests(unittest.TestCase):
    def test_whole_range_mean_of_linear_curve(self):
        x = [0, 1, 2, 3, 4]
        y = [0, 1, 2, 3, 4]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 4), 2.0)

    def test_constant_curve_sub_interval(self):
        # Mean of y = 5 over any sub-interval is 5.
        x = [0, 1, 2, 3, 4]
        y = [5, 5, 5, 5, 5]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 5.0)

    def test_linear_curve_sub_interval(self):
        # Mean of y = x over [1, 2] is 1.5.
        x = [0, 1, 2, 3, 4]
        y = [0, 1, 2, 3, 4]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 2), 1.5)

    def test_interpolated_endpoints(self):
        # y = 2x on [0, 4]; mean over [0.5, 3.5] is 4.
        x = [0, 1, 2, 3, 4]
        y = [0, 2, 4, 6, 8]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.5, 3.5), 4.0)

    def test_missing_points_are_ignored(self):
        # Constant 7 with a missing sample in the middle still averages to 7.
        x = [0, 1, 2, 3, 4]
        y = [7, None, 7, None, 7]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 7.0)

    def test_start_not_less_than_end_raises(self):
        x = [0, 1, 2]
        y = [0, 1, 2]
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, 2, 1)
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, 1, 1)

    def test_outside_data_raises(self):
        x = [0, 1, 2]
        y = [0, 1, 2]
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, -1, 1)
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, 1, 3)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1], 0, 1)


if __name__ == "__main__":
    unittest.main()
