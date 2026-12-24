"""Tests for series.py, written against DESCRIPTION.md."""
import math
import unittest

import series


class MovingAverageTest(unittest.TestCase):
    def assertSeries(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for i, (a, e) in enumerate(zip(actual, expected)):
            with self.subTest(index=i):
                if e is None:
                    self.assertIsNone(a)
                else:
                    self.assertIsNotNone(a)
                    self.assertAlmostEqual(a, e)

    def test_window_is_centred(self):
        self.assertSeries(series.moving_average([1, 2, 4, 8, 16], 3),
                          [None, 7 / 3, 14 / 3, 28 / 3, None])

    def test_wider_window_is_centred(self):
        self.assertSeries(series.moving_average([0, 0, 0, 5, 0, 0, 0], 5),
                          [None, None, 1, 1, 1, None, None])

    def test_window_of_one_returns_values(self):
        self.assertSeries(series.moving_average([3, 1, 4], 1), [3, 1, 4])

    def test_window_longer_than_series(self):
        self.assertSeries(series.moving_average([1, 2], 5), [None, None])

    def test_empty_series(self):
        self.assertEqual(series.moving_average([], 3), [])

    def test_invalid_window(self):
        for window in (0, -1, 2, 4):
            with self.subTest(window=window):
                with self.assertRaises(ValueError):
                    series.moving_average([1, 2, 3], window)


class CircularMeanTest(unittest.TestCase):
    def assertAngle(self, actual, expected):
        self.assertTrue(0 <= actual < 360, actual)
        difference = (actual - expected + 180) % 360 - 180
        self.assertAlmostEqual(difference, 0)

    def test_means(self):
        cases = [([42], 42), ([10, 20, 30], 20), ([350, 10], 0),
                 ([340, 0], 350), ([-90], 270), ([725], 5),
                 ([0, 0, 90], math.degrees(math.atan2(1, 2)))]
        for angles, expected in cases:
            with self.subTest(angles=angles):
                self.assertAngle(series.circular_mean(angles), expected)

    def test_tiny_negative_angle_is_not_360(self):
        self.assertEqual(series.circular_mean([-1e-20]), 0.0)


class HalfLifeTest(unittest.TestCase):
    def test_exact_decay(self):
        times = [0, 1, 2, 5, 9]
        counts = [1000 * 0.5 ** (t / 3) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 3)

    def test_uses_unit_of_times(self):
        self.assertAlmostEqual(
            series.half_life([100, 160, 220], [80, 40, 20]), 60)

    def test_noisy_data_is_fitted(self):
        # log2 counts are 10, 8, 8, 7: least-squares slope is -0.9
        counts = [1024, 256, 256, 128]
        self.assertAlmostEqual(
            series.half_life([0, 1, 2, 3], counts), 1 / 0.9)


class AutocorrelationTest(unittest.TestCase):
    def test_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([2, 7, 1, 8], 0), 1)

    def test_known_values(self):
        for lag, expected in [(1, 0.4), (2, -0.1), (3, -0.4), (4, -0.4)]:
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation([1, 2, 3, 4, 5], lag), expected)

    def test_alternating_series(self):
        self.assertAlmostEqual(
            series.autocorrelation([1, -1, 1, -1], 1), -0.75)

    def test_invalid_lag(self):
        for lag in (-1, 3, 4):
            with self.subTest(lag=lag):
                with self.assertRaises(ValueError):
                    series.autocorrelation([1, 2, 3], lag)


if __name__ == "__main__":
    unittest.main()
