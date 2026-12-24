"""Unit tests for integrate.py, following the rules in DESCRIPTION.md."""

import unittest

import integrate


class TestTrapezoid(unittest.TestCase):
    def test_uniform_linear(self):
        # Area under y = x on [0, 2] is 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_constant(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 3], [4, 4, 4, 4]), 12.0)

    def test_single_interval(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [1, 3]), 4.0)

    def test_nonuniform_spacing(self):
        # Segments: [0,1] avg height 0.5 -> 0.5; [1,3] height 1 -> 2.0; total 2.5.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [0, 1, 1]), 2.5)

    def test_missing_y_is_skipped(self):
        # Point (1, None) is dropped; remaining segments: [0,2] avg 1 -> 2; [2,3] avg 2.5 -> 2.5.
        result = integrate.trapezoid([0, 1, 2, 3], [0, None, 2, 3])
        self.assertAlmostEqual(result, 4.5)

    def test_negative_values(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [-1, -1, -1]), -2.0)

    def test_fewer_than_two_points_gives_zero(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([5], [7]), 0.0)

    def test_all_missing_gives_zero(self):
        self.assertEqual(integrate.trapezoid([0, 1, 2], [None, None, None]), 0.0)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1, 2], [0, 1])


class TestMeanBetween(unittest.TestCase):
    def test_linear_on_grid(self):
        # Mean of y = x over [0, 2] is 1.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0, 2), 1.0)

    def test_constant_curve(self):
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2, 3], [5, 5, 5, 5], 0.5, 2.5), 5.0)

    def test_endpoints_between_samples(self):
        # y = x, interval [0.5, 1.5]: mean is 1.0.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 1.5), 1.0)

    def test_endpoints_on_samples(self):
        # y = 2x on [1, 3]: mean is 4.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2, 3], [0, 2, 4, 6], 1, 3), 4.0)

    def test_nonuniform_samples(self):
        # Curve: (0,0),(1,1),(3,1) on [0,3]; area = 2.5, mean = 2.5/3.
        result = integrate.mean_between([0, 1, 3], [0, 1, 1], 0, 3)
        self.assertAlmostEqual(result, 2.5 / 3.0)

    def test_missing_y_is_skipped(self):
        # Drop (1, None); curve is y=x on [0,2] with the point at 1 removed, mean 1.
        result = integrate.mean_between([0, 1, 2], [0, None, 2], 0, 2)
        self.assertAlmostEqual(result, 1.0)

    def test_start_not_less_than_end_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 2, 2)
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 2, 1)

    def test_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], -1, 1)
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1, 3)

    def test_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1], 0, 1)


if __name__ == "__main__":
    unittest.main()
