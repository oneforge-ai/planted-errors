"""Tests for integrate.py, with expected values worked out by hand."""

import unittest

import integrate


class TrapezoidTest(unittest.TestCase):
    def test_single_interval(self):
        self.assertAlmostEqual(integrate.trapezoid([1, 3], [2, 4]), 6.0)

    def test_even_spacing(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 4]), 3.0)

    def test_uneven_spacing(self):
        # y = x: the integral from 0 to 4 is 8.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 4], [0, 1, 4]), 8.0)

    def test_negative_values(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [-1, -3, -1]), -4.0)

    def test_missing_interior_point_is_bridged(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3, 4], [0, 1, None, 3, 4]), 8.0)

    def test_missing_second_point(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [0, None, 2, 3]), 4.5)

    def test_missing_end_points(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [None, 1, 1, None]), 1.0)

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2.0)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1], [1])


class MeanBetweenTest(unittest.TestCase):
    def test_constant_curve(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [5, 5, 5], 0, 2), 5.0)

    def test_limits_between_points(self):
        # y = 2x, so the mean from 0.5 to 2.5 is 3.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, 2, 4, 6], 0.5, 2.5), 3.0)

    def test_both_limits_in_one_interval(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 10], [0, 10], 2, 4), 3.0)

    def test_nonlinear_curve(self):
        # Curve points (0.5, 0.5), (1, 1), (1.5, 2): area is 1.125.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 1, 3], 0.5, 1.5), 1.125)

    def test_uneven_spacing(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 4], [0, 1, 4], 0, 4), 2.0)

    def test_missing_point_is_bridged(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 4], 0.5, 1.5), 2.0)

    def test_start_not_less_than_end(self):
        for start, end in [(1, 1), (2, 1)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 1, 2], [0, 1, 2], start, end)

    def test_limits_outside_data(self):
        for start, end in [(-1, 1), (1, 3)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 1, 2], [0, 1, 2], start, end)

    def test_limit_in_missing_end_is_outside_data(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [None, 1, 2], 0, 2)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [1], 0, 1)


if __name__ == "__main__":
    unittest.main()
