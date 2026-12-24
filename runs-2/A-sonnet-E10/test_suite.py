"""Tests for integrate.py.

DESCRIPTION.md defines the two functions and says a missing y is None.
It does not say what to do with a missing y or with bad input. The tests of
those cases record what the module currently does.
"""
import unittest

import integrate


class TrapezoidTest(unittest.TestCase):
    def test_constant(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [3, 3, 3]), 6.0)

    def test_linear_uneven_spacing(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 4], [0, 2, 8]), 16.0)

    def test_piecewise(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [0, 4, 0]), 6.0)

    def test_negative_values(self):
        self.assertAlmostEqual(
            integrate.trapezoid([-2, 0, 2], [-1, -3, -1]), -8.0)

    def test_fewer_than_two_points(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([1], [5]), 0.0)

    def test_missing_y_is_bridged(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [0, None, 4]), 4.0)

    def test_missing_y_at_ends_is_not_extrapolated(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [None, 2, 2, None]), 2.0)

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2.0)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1], [1])


class MeanBetweenTest(unittest.TestCase):
    # y = 2x at x = 0..4.
    X = [0, 1, 2, 3, 4]
    Y = [0, 2, 4, 6, 8]

    def test_whole_range(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, self.Y, 0, 4), 4.0)

    def test_part_of_range_on_points(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, self.Y, 1, 3), 4.0)

    def test_ends_between_points(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, self.Y, 0.5, 2.5), 3.0)

    def test_both_ends_in_one_segment(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, self.Y, 1.25, 1.75), 3.0)

    def test_constant_curve(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, [7] * 5, 1, 2), 7.0)

    def test_uneven_spacing(self):
        # Area from 0 to 3 is 2 + 8 = 10.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 3, 10], [0, 4, 4, 4], 0, 3), 10 / 3)

    def test_missing_y_is_interpolated_over(self):
        self.assertAlmostEqual(
            integrate.mean_between(self.X, [0, None, 4, None, 8], 0, 4), 4.0)

    def test_start_not_less_than_end(self):
        for start, end in [(2, 2), (3, 1)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between(self.X, self.Y, start, end)

    def test_outside_data(self):
        for start, end in [(-1, 2), (2, 5)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between(self.X, self.Y, start, end)

    def test_missing_end_value_shrinks_data(self):
        with self.assertRaises(ValueError):
            integrate.mean_between(self.X, [None, 2, 4, 6, 8], 0, 2)

    def test_no_data(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([], [], 0, 1)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [1], 0, 1)


if __name__ == "__main__":
    unittest.main()
