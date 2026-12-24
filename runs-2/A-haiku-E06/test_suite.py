"""Tests for integrate.py, written from the rules in DESCRIPTION.md."""

import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def test_linear_function_exact(self):
        # Integral of y = x over [0, 2] is 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_constant_function(self):
        # Integral of y = 3 over [0, 4] is 12.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 4], [3, 3, 3, 3]), 12.0)

    def test_two_points_single_interval(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [1, 3]), 4.0)

    def test_uneven_spacing(self):
        # Segments: [0,1] avg 1 -> 1; [1,4] avg 2.5 -> 7.5; total 8.5.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 4], [1, 2, 3]), 8.5)

    def test_last_interval_is_included(self):
        # Only the final interval contributes: (0+0)/2 for first, (0+10)/2 for last.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 0, 10]), 5.0)

    def test_negative_values_and_reversed_direction(self):
        # y = -x over [0, 2] is -2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, -1, -2]), -2.0)

    def test_missing_y_is_dropped(self):
        # Point (1, None) is removed; remaining points (0,0),(2,4),(3,6).
        # Areas: 2*(0+4)/2 = 4, 1*(4+6)/2 = 5; total 9.
        x = [0, 1, 2, 3]
        y = [0, None, 4, 6]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 9.0)

    def test_fewer_than_two_points_gives_zero(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([1], [5]), 0.0)
        self.assertEqual(integrate.trapezoid([1, 2], [5, None]), 0.0)

    def test_returns_float(self):
        self.assertIsInstance(integrate.trapezoid([0, 1], [1, 1]), float)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1, 2], [0, 1])


class MeanBetweenTests(unittest.TestCase):
    def test_linear_mean_is_midpoint_value(self):
        # Mean of y = x over [0, 2] is 1.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0, 2), 1.0)

    def test_constant_curve(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [7, 7, 7, 7], 0.5, 2.5), 7.0
        )

    def test_interpolated_endpoints(self):
        # Mean of y = x over [0.5, 1.5] is 1.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 1.5), 1.0)

    def test_window_inside_single_segment(self):
        # y = 2x over [0.25, 0.75] has mean 1.
        self.assertAlmostEqual(integrate.mean_between([0, 1], [0, 2], 0.25, 0.75), 1.0)

    def test_window_spanning_known_points(self):
        # y = x^2 sampled at integers; on [0, 3] the piecewise-linear mean is
        # (trapezoid over 0,1,2,3 of 0,1,4,9) / 3 = ((0+1)/2 + (1+4)/2 + (4+9)/2)/3
        # = (0.5 + 2.5 + 6.5)/3 = 3.0.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, 1, 4, 9], 0, 3), 3.0
        )

    def test_missing_y_is_dropped(self):
        # Points (0,0),(2,2) remain after dropping (1, None); mean of y = x on [0,2] is 1.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 2], 0, 2), 1.0
        )

    def test_start_not_less_than_end_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [0, 1], 1, 1)
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [0, 1], 1, 0)

    def test_window_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], -1, 1)
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1, 3)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1], 0, 1)


if __name__ == "__main__":
    unittest.main()
