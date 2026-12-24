"""Tests for integrate.py, with expected values worked out by hand."""
import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def test_two_points(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [1, 3]), 4.0)

    def test_includes_last_interval(self):
        # intervals: 0.5 + 2.5 + 6.5
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [0, 1, 4, 9]), 9.5)

    def test_uneven_spacing(self):
        # intervals: 1*(2+4)/2 + 3*(4+0)/2
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 4], [2, 4, 0]), 9.0)

    def test_negative_values(self):
        self.assertAlmostEqual(
            integrate.trapezoid([-2, -1, 0], [-3, -3, -3]), -6.0)

    def test_missing_y_is_bridged(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [0, None, 4]), 4.0)

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2.0)

    def test_fewer_than_two_points_has_no_area(self):
        for x, y in (([], []), ([1], [5]), ([0, 1], [None, 5])):
            with self.subTest(x=x, y=y):
                self.assertEqual(integrate.trapezoid(x, y), 0.0)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1], [1])


class MeanBetweenTests(unittest.TestCase):
    def test_constant_curve(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [5, 5, 5], 0, 2), 5.0)

    def test_linear_curve_between_samples(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 10], [0, 20], 2, 4), 6.0)

    def test_inner_points_and_uneven_width(self):
        # curve: (0.5, 1), (1, 2), (3, 2), (3.5, 1); area 0.75 + 4 + 0.75
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 3, 4], [0, 2, 2, 0], 0.5, 3.5),
            5.5 / 3)

    def test_whole_range(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 2, 0], 0, 2), 1.0)

    def test_missing_y_is_interpolated_over(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 4], 0, 2), 2.0)

    def test_start_not_less_than_end(self):
        for start, end in ((1, 1), (2, 1)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 3], [1, 1], start, end)

    def test_outside_data(self):
        for start, end in ((-1, 1), (1, 4)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 3], [1, 1], start, end)

    def test_missing_end_value_is_not_extrapolated(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [1, 1, None], 0, 2)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [1], 0, 1)


if __name__ == "__main__":
    unittest.main()
