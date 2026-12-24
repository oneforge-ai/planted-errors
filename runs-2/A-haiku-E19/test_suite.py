"""Tests for series.py, written from the rules in DESCRIPTION.md."""
import math
import unittest

import series


def angle_diff(a, b):
    """Smallest signed difference between two angles in degrees."""
    d = (a - b) % 360.0
    return min(d, 360.0 - d)


class TestMovingAverage(unittest.TestCase):

    def test_window_one_returns_values(self):
        values = [3.0, -1.0, 4.5]
        self.assertEqual(series.moving_average(values, 1), values)

    def test_window_three(self):
        result = series.moving_average([1, 2, 3, 4, 5], 3)
        self.assertEqual(result, [None, 2, 3, 4, None])

    def test_window_five_centred(self):
        values = [1, 2, 3, 4, 5, 6, 7]
        result = series.moving_average(values, 5)
        self.assertEqual(result[:2], [None, None])
        self.assertEqual(result[-2:], [None, None])
        self.assertAlmostEqual(result[2], 3.0)
        self.assertAlmostEqual(result[3], 4.0)
        self.assertAlmostEqual(result[4], 5.0)

    def test_output_length_matches_input(self):
        values = list(range(10))
        self.assertEqual(len(series.moving_average(values, 3)), 10)

    def test_edges_are_none(self):
        result = series.moving_average([9, 8, 7, 6, 5, 4], 5)
        self.assertIsNone(result[0])
        self.assertIsNone(result[1])
        self.assertIsNone(result[-1])
        self.assertIsNone(result[-2])

    def test_constant_series_stays_constant(self):
        result = series.moving_average([2.5] * 6, 3)
        self.assertEqual(result[1:-1], [2.5] * 4)

    def test_window_larger_than_series_gives_all_none(self):
        self.assertEqual(series.moving_average([1, 2, 3], 5), [None, None, None])

    def test_empty_series(self):
        self.assertEqual(series.moving_average([], 3), [])

    def test_even_window_raises(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3, 4], 2)

    def test_zero_window_raises(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], 0)

    def test_negative_window_raises(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], -3)


class TestCircularMean(unittest.TestCase):

    def assertAngleClose(self, actual, expected, places=7):
        self.assertLess(angle_diff(actual, expected), 10 ** -places,
                        f"{actual} is not close to {expected}")

    def test_single_angle(self):
        self.assertAngleClose(series.circular_mean([45.0]), 45.0)

    def test_identical_angles(self):
        self.assertAngleClose(series.circular_mean([90, 90, 90]), 90.0)

    def test_simple_mean(self):
        self.assertAngleClose(series.circular_mean([10, 20, 30]), 20.0)

    def test_wraps_around_zero(self):
        # mean of 350 and 10 is 0, not 180
        self.assertAngleClose(series.circular_mean([350, 10]), 0.0)

    def test_wraps_around_zero_asymmetric(self):
        # mean of 350 and 30 is 10
        self.assertAngleClose(series.circular_mean([350, 30]), 10.0)

    def test_negative_input_equivalent(self):
        self.assertAngleClose(series.circular_mean([-90]), 270.0)

    def test_result_in_range(self):
        for angles in ([10, 200], [359, 1], [270, 270], [-30, -40]):
            result = series.circular_mean(angles)
            self.assertGreaterEqual(result, 0.0)
            self.assertLess(result, 360.0)

    def test_angle_above_360_is_same_direction(self):
        self.assertAngleClose(series.circular_mean([370, 380]), 15.0)


class TestHalfLife(unittest.TestCase):

    def test_exact_decay_half_life_five(self):
        # counts halve every 5 time units
        times = list(range(0, 21))
        counts = [100 * 2 ** (-t / 5) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 5.0, places=6)

    def test_two_points(self):
        self.assertAlmostEqual(series.half_life([0, 10], [100, 50]), 10.0,
                               places=6)

    def test_different_starting_count(self):
        times = [0, 1, 2, 3, 4]
        counts = [1000 * 0.5 ** t for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 1.0, places=6)

    def test_time_scaling(self):
        times = [0, 1, 2, 3, 4, 5]
        counts = [64 * 0.5 ** t for t in times]
        base = series.half_life(times, counts)
        scaled = series.half_life([2 * t for t in times], counts)
        self.assertAlmostEqual(scaled, 2 * base, places=9)

    def test_count_scaling_does_not_change_result(self):
        times = [0, 2, 4, 6, 8]
        counts = [50 * 0.8 ** t for t in times]
        base = series.half_life(times, counts)
        scaled = series.half_life(times, [7 * c for c in counts])
        self.assertAlmostEqual(scaled, base, places=9)


class TestAutocorrelation(unittest.TestCase):

    def test_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([1, 4, 2, 8, 5], 0), 1.0)

    def test_alternating_lag_one(self):
        # mean 0; top = -3, bottom = 4
        self.assertAlmostEqual(series.autocorrelation([1, -1, 1, -1], 1), -0.75)

    def test_alternating_lag_two(self):
        # mean 0; top = 1 + 1 = 2, bottom = 4
        self.assertAlmostEqual(series.autocorrelation([1, -1, 1, -1], 2), 0.5)

    def test_hand_computed_lag_two(self):
        # mean 2; deviations -1, 0, 1; top = -1; bottom = 2
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3], 2), -0.5)

    def test_shift_invariant(self):
        values = [2.0, 7.0, 1.0, 8.0, 2.0, 8.0]
        base = series.autocorrelation(values, 2)
        shifted = series.autocorrelation([v + 100 for v in values], 2)
        self.assertAlmostEqual(shifted, base)

    def test_scale_invariant(self):
        values = [2.0, 7.0, 1.0, 8.0, 2.0, 8.0]
        base = series.autocorrelation(values, 1)
        scaled = series.autocorrelation([3 * v for v in values], 1)
        self.assertAlmostEqual(scaled, base)

    def test_result_within_bounds(self):
        values = [0.3, 1.2, -0.5, 2.2, 0.9, -1.1, 0.4]
        for lag in range(len(values)):
            r = series.autocorrelation(values, lag)
            self.assertGreaterEqual(r, -1.0 - 1e-12)
            self.assertLessEqual(r, 1.0 + 1e-12)

    def test_negative_lag_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], -1)

    def test_lag_equal_to_length_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], 3)


if __name__ == "__main__":
    unittest.main()
