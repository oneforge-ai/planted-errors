"""Tests for integrate.py, following the rules in DESCRIPTION.md."""

import unittest

import integrate


class TrapezoidTests(unittest.TestCase):

    def test_single_segment(self):
        # Area of a trapezoid with parallel sides 0 and 4 and width 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [0, 4]), 4.0)

    def test_several_segments(self):
        # Segments: (0,0)-(1,1) gives 0.5, (1,1)-(2,4) gives 2.5.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 4]), 3.0)

    def test_constant_curve(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [2, 2, 2]), 6.0)

    def test_uneven_spacing(self):
        # (0,1)-(0.5,3) gives 0.5*2 = 1.0; (0.5,3)-(3,3) gives 2.5*3 = 7.5.
        self.assertAlmostEqual(integrate.trapezoid([0, 0.5, 3], [1, 3, 3]), 8.5)

    def test_negative_values_give_negative_area(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [-1, -1, -1]), -2.0)

    def test_crossing_zero(self):
        # Triangle above the axis and triangle below it cancel out.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 0]), 1.0)
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [1, 0, 1]), 1.0)

    def test_missing_points_are_skipped(self):
        # With the middle point missing, the rule runs from (0,0) to (2,4).
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, None, 4]), 4.0)

    def test_missing_first_and_last(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [None, 2, 2, None]), 2.0)

    def test_all_missing_gives_zero(self):
        self.assertEqual(integrate.trapezoid([0, 1, 2], [None, None, None]), 0.0)

    def test_fewer_than_two_points_gives_zero(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([1], [5]), 0.0)
        self.assertEqual(integrate.trapezoid([1], [None]), 0.0)

    def test_returns_float(self):
        self.assertIsInstance(integrate.trapezoid([0, 1], [1, 2]), float)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1, 2], [0, 1])
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1], [0, 1, 2])


class MeanBetweenTests(unittest.TestCase):

    def test_constant_curve_mean_is_the_constant(self):
        x = [0, 1, 2]
        y = [3, 3, 3]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 2), 3.0)
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.5, 1.7), 3.0)

    def test_linear_curve_full_range(self):
        # Mean of y = x over [0, 2] is 1.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 2], 0, 2), 1.0)

    def test_linear_curve_inner_interval(self):
        # Mean of y = x over [0.5, 1.5] is 1.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 1.5), 1.0)

    def test_uses_interior_points(self):
        # Piecewise curve 0 -> 1 -> 4 over [0, 2]: area 3, so mean 1.5.
        # A straight line from the endpoints would wrongly give 2.0.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 4], 0, 2), 1.5)

    def test_interior_interval_with_interpolated_ends(self):
        # On [0.5, 1.5] the curve is 0.5 -> 1 -> 2.5, area 1.25 over width 1.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 4], 0.5, 1.5), 1.25)

    def test_endpoints_on_data_points(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 4], 1, 2), 2.5)

    def test_missing_values_are_interpolated_over(self):
        # The missing middle point is bridged; the curve is y = x on [0, 2].
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 2], 0, 2), 1.0)

    def test_unsorted_start_end_order_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 2, 0)

    def test_start_equal_end_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1, 1)

    def test_start_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], -1, 1)

    def test_end_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1, 3)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1], 0, 1)


if __name__ == "__main__":
    unittest.main()
