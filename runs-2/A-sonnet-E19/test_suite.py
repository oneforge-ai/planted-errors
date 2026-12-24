"""Tests for series.py, based on the rules in DESCRIPTION.md."""
import math
import unittest

import series


class MovingAverageTest(unittest.TestCase):
    def test_centred_with_none_at_edges(self):
        self.assertEqual(series.moving_average([1, 2, 6, 4, 5], 3),
                         [None, 3.0, 4.0, 5.0, None])

    def test_wider_window(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 10], 5),
                         [None, None, 4.0, None, None])

    def test_window_of_one_returns_values(self):
        self.assertEqual(series.moving_average([3, -1, 2], 1), [3, -1, 2])

    def test_window_longer_than_series(self):
        self.assertEqual(series.moving_average([1, 2], 5), [None, None])

    def test_empty_series(self):
        self.assertEqual(series.moving_average([], 3), [])

    def test_even_or_non_positive_window_rejected(self):
        for window in (0, -1, -3, 2, 4):
            with self.subTest(window=window):
                with self.assertRaises(ValueError):
                    series.moving_average([1, 2, 3, 4, 5], window)


class CircularMeanTest(unittest.TestCase):
    def assertDirection(self, angles, expected):
        result = series.circular_mean(angles)
        self.assertGreaterEqual(result, 0.0)
        self.assertLess(result, 360.0)
        # compare on the circle, so 359.999999 matches 0
        difference = (result - expected + 180.0) % 360.0 - 180.0
        self.assertAlmostEqual(difference, 0.0, places=7)

    def test_simple_mean(self):
        self.assertDirection([10, 20, 30], 20)

    def test_wraps_around_zero(self):
        self.assertDirection([350, 10], 0)
        self.assertDirection([340, 0, 350], 350)

    def test_negative_and_large_angles(self):
        self.assertDirection([-90], 270)
        self.assertDirection([730], 10)

    def test_very_small_negative_angle(self):
        self.assertDirection([-1e-15], 0)

    def test_direction_not_arithmetic_mean(self):
        # vector sum of (1, 0), (1, 0), (0, 1) is (2, 1)
        self.assertDirection([0, 0, 90], math.degrees(math.atan(0.5)))


class HalfLifeTest(unittest.TestCase):
    def test_counts_that_halve_every_unit(self):
        self.assertAlmostEqual(
            series.half_life([0, 1, 2, 3], [800, 400, 200, 100]), 1.0)

    def test_uneven_times_and_offset(self):
        times = [5, 7, 12, 20]
        counts = [1000 * 0.5 ** (t / 4) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 4.0)

    def test_natural_exponential(self):
        times = [0.0, 0.5, 1.5, 3.0]
        counts = [50 * math.exp(-0.2 * t) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts),
                               math.log(2) / 0.2)

    def test_result_follows_unit_of_time(self):
        counts = [900, 500, 260, 140]
        hours = series.half_life([0, 1, 2, 3], counts)
        minutes = series.half_life([0, 60, 120, 180], counts)
        self.assertAlmostEqual(minutes, 60 * hours)


class AutocorrelationTest(unittest.TestCase):
    # mean 2.5, deviations -1.5, -0.5, 0.5, 1.5, sum of squares 5
    values = [1, 2, 3, 4]

    def test_known_values(self):
        for lag, expected in enumerate([1.0, 0.25, -0.3, -0.45]):
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation(self.values, lag), expected)

    def test_offset_and_scale_do_not_matter(self):
        moved = [10 * v + 100 for v in self.values]
        self.assertAlmostEqual(series.autocorrelation(moved, 1), 0.25)

    def test_lag_out_of_range_rejected(self):
        for lag in (-1, 4, 5):
            with self.subTest(lag=lag):
                with self.assertRaises(ValueError):
                    series.autocorrelation(self.values, lag)


if __name__ == "__main__":
    unittest.main()
