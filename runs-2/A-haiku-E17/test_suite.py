"""Tests for series.py, written from DESCRIPTION.md."""
import math
import unittest

import series


def circular_distance(a, b):
    """Smallest absolute difference between two angles in degrees."""
    d = (a - b) % 360.0
    return min(d, 360.0 - d)


class TestMovingAverage(unittest.TestCase):

    def test_centred_window_of_three(self):
        result = series.moving_average([1, 2, 3, 4, 5], 3)
        self.assertEqual(result, [None, 2.0, 3.0, 4.0, None])

    def test_centred_window_of_five(self):
        result = series.moving_average([1, 2, 3, 4, 5, 6, 7], 5)
        self.assertEqual(result, [None, None, 3.0, 4.0, 5.0, None, None])

    def test_window_one_returns_values(self):
        result = series.moving_average([4, 7, 1], 1)
        self.assertEqual(result, [4.0, 7.0, 1.0])

    def test_output_length_matches_input(self):
        values = list(range(10))
        self.assertEqual(len(series.moving_average(values, 3)), 10)

    def test_window_larger_than_series_gives_all_none(self):
        result = series.moving_average([1, 2, 3], 5)
        self.assertEqual(result, [None, None, None])

    def test_constant_series_is_unchanged_in_middle(self):
        result = series.moving_average([2.5] * 6, 3)
        self.assertEqual(result[0], None)
        self.assertEqual(result[-1], None)
        for v in result[1:-1]:
            self.assertAlmostEqual(v, 2.5)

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

    def test_simple_mean(self):
        self.assertAlmostEqual(series.circular_mean([10, 20, 30]), 20.0)

    def test_wraparound_across_zero(self):
        angle = series.circular_mean([350, 10])
        self.assertLess(circular_distance(angle, 0.0), 1e-9)

    def test_wraparound_result_in_range(self):
        angle = series.circular_mean([350, 10])
        self.assertTrue(0.0 <= angle < 360.0)

    def test_single_angle(self):
        self.assertAlmostEqual(series.circular_mean([123.0]), 123.0)

    def test_negative_angle_normalised(self):
        angle = series.circular_mean([-30.0])
        self.assertAlmostEqual(angle, 330.0)

    def test_opposite_angles_are_not_a_direction_but_do_not_crash(self):
        # Mean resultant length is zero; the direction is undefined.
        # We only require that a number is returned.
        angle = series.circular_mean([0.0, 180.0])
        self.assertIsInstance(angle, float)

    def test_result_in_zero_to_360(self):
        angle = series.circular_mean([170, 190, 200])
        self.assertTrue(0.0 <= angle < 360.0)
        # Mean of the unit vectors is at about 186.7 degrees.
        self.assertLess(circular_distance(angle, 186.7), 0.1)


class TestHalfLife(unittest.TestCase):

    def test_exact_decay_three_units(self):
        times = list(range(11))
        counts = [100.0 * math.exp(-t * math.log(2) / 3.0) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 3.0, places=9)

    def test_exact_decay_half_unit(self):
        times = [0.0, 0.5, 1.0, 1.5, 2.0]
        counts = [5.0 * 2.0 ** (-t / 0.5) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 0.5, places=9)

    def test_scale_of_counts_does_not_change_result(self):
        times = [0, 1, 2, 3, 4]
        counts = [8.0 * 0.5 ** t for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 1.0, places=9)

    def test_unit_of_times_is_kept(self):
        times = [0, 60, 120, 180]
        counts = [0.5 ** (t / 60.0) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 60.0, places=9)

    def test_growth_gives_negative_value(self):
        times = [0, 1, 2]
        counts = [1.0, 2.0, 4.0]
        self.assertLess(series.half_life(times, counts), 0.0)

    def test_nonpositive_count_raises(self):
        with self.assertRaises(ValueError):
            series.half_life([0, 1, 2], [1.0, 0.0, 0.5])


class TestAutocorrelation(unittest.TestCase):

    def test_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 0), 1.0)

    def test_lag_one_known_value(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 1), 0.4)

    def test_lag_two_known_value(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 2), -0.1)

    def test_lag_is_in_points_not_index_offset(self):
        values = [1, 3, 2, 5, 4, 6, 5, 8]
        expected = series.autocorrelation(values, 2)
        mean = sum(values) / len(values)
        top = sum((values[i] - mean) * (values[i + 2] - mean)
                  for i in range(len(values) - 2))
        bottom = sum((v - mean) ** 2 for v in values)
        self.assertAlmostEqual(expected, top / bottom)

    def test_alternating_series_negative_at_lag_one(self):
        values = [1, -1, 1, -1, 1, -1]
        self.assertLess(series.autocorrelation(values, 1), 0.0)

    def test_lag_equal_to_length_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], 3)

    def test_negative_lag_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], -1)


if __name__ == "__main__":
    unittest.main()
