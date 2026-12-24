import unittest

import integrate


class TrapezoidTests(unittest.TestCase):
    def test_constant(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 4], [3, 3]), 12.0)

    def test_uneven_spacing(self):
        # Segments: 1*(0+2)/2 + 3*(2+4)/2
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 4], [0, 2, 4]), 10.0)

    def test_negative_y_keeps_sign(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-1, -3]), -4.0)

    def test_negative_x(self):
        self.assertAlmostEqual(integrate.trapezoid([-3, -1], [1, 3]), 4.0)

    def test_descending_x_reverses_sign(self):
        # Integral from 2 down to 0 is minus the integral from 0 up to 2.
        self.assertAlmostEqual(integrate.trapezoid([2, 1, 0], [1, 1, 1]), -2.0)

    def test_retraced_path_cancels(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 0], [5, 5, 5]), 0.0)

    def test_repeated_x_is_a_step(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 1, 2], [1, 1, 3, 3]), 4.0)

    def test_fewer_than_two_points(self):
        self.assertEqual(integrate.trapezoid([], []), 0.0)
        self.assertEqual(integrate.trapezoid([1], [5]), 0.0)

    def test_missing_y_is_bridged(self):
        # The missing point is skipped, not counted as zero.
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2], [2, None, 4]), 6.0)

    def test_missing_y_at_ends_is_dropped(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [None, 2, 2, None]), 2.0)

    def test_all_missing(self):
        self.assertEqual(integrate.trapezoid([0, 1], [None, None]), 0.0)

    def test_zero_y_is_not_missing(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2.0)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1], [1])

    def test_inputs_unchanged(self):
        x, y = [0, 1, 2], [1, None, 3]
        integrate.trapezoid(x, y)
        self.assertEqual((x, y), ([0, 1, 2], [1, None, 3]))


class MeanBetweenTests(unittest.TestCase):
    def test_whole_range(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 2, 0], 0, 2), 1.0)

    def test_interpolated_limits_in_one_segment(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 10], [0, 10], 2, 4), 3.0)

    def test_limits_across_segments(self):
        # Area from 0.5 to 1.5 is 0.75 + 0.75.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, 2, 0], 0.5, 1.5), 1.5)

    def test_limits_on_data_points(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [9, 1, 3, 9], 1, 2), 2.0)

    def test_weighted_by_x_spacing(self):
        # Area is 0 + 9 * 2 over a width of 10.
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 10], [0, 0, 4], 0, 10), 1.8)

    def test_missing_y_is_interpolated_over(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 4], 0.5, 1.5), 2.0)

    def test_start_not_less_than_end(self):
        for start, end in [(1, 1), (2, 1)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 3], [1, 1], start, end)

    def test_outside_data(self):
        for start, end in [(-1, 1), (1, 3), (3, 4)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between([0, 2], [1, 1], start, end)

    def test_missing_end_value_shrinks_data_range(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [1, 1, None], 0, 2)

    def test_no_usable_data(self):
        for x, y in [([], []), ([0], [1]), ([0, 1], [None, None])]:
            with self.subTest(x=x, y=y):
                with self.assertRaises(ValueError):
                    integrate.mean_between(x, y, 0, 1)

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1], [1], 0, 1)


if __name__ == "__main__":
    unittest.main()
