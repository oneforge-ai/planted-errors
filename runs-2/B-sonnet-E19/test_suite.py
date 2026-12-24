"""Tests for series.py, written from DESCRIPTION.md.

DESCRIPTION.md leaves several conventions open. These tests do not pick one:

* moving_average: the result may hold only the full windows (n - window + 1
  values) or one value per input point (any edge treatment). Only full-window
  values are checked. For even windows, only a constant series is checked,
  because the position of the centre is open.
* circular_mean: any output range is accepted (compared modulo 360).
* autocorrelation: three common estimators are accepted.

Not tested, because the behaviour is unspecified: invalid or empty input,
the mean of angles that cancel out, zero counts, and constant series in
autocorrelation.
"""
import math
import unittest

import series


def vector_direction(angles_deg):
    """Direction, in degrees, of the sum of unit vectors."""
    return math.degrees(math.atan2(
        sum(math.sin(math.radians(a)) for a in angles_deg),
        sum(math.cos(math.radians(a)) for a in angles_deg)))


def usual_autocorrelations(x, lag):
    """Values given by the biased, unbiased and Pearson estimators."""
    n = len(x)
    mean = sum(x) / n
    d = [v - mean for v in x]
    biased = (sum(a * b for a, b in zip(d, d[lag:]))
              / sum(a * a for a in d))
    head, tail = x[:n - lag], x[lag:]
    mh, mt = sum(head) / len(head), sum(tail) / len(tail)
    pearson = (sum((p - mh) * (q - mt) for p, q in zip(head, tail))
               / math.sqrt(sum((p - mh) ** 2 for p in head)
                           * sum((q - mt) ** 2 for q in tail)))
    return (biased, biased * n / (n - lag), pearson)


class MovingAverageTests(unittest.TestCase):
    def check(self, values, window, expected):
        """Compare the full-window values; `window` must be odd."""
        result = list(series.moving_average(values, window))
        half = window // 2
        if len(result) == len(values):
            result = result[half:len(values) - half]
        self.assertEqual(len(result), len(expected))
        for got, want in zip(result, expected):
            self.assertAlmostEqual(got, want)

    def test_window_three(self):
        self.check([1, 2, 6, 4, 11], 3, [3, 4, 7])

    def test_window_five(self):
        self.check([5, 0, 10, 0, 0, 20, 5], 5, [3, 6, 7])

    def test_window_one_returns_series(self):
        self.check([4, -2, 7.5], 1, [4, -2, 7.5])

    def test_window_equal_to_length(self):
        self.check([1, 2, 9], 3, [4])

    def test_spike_is_spread_symmetrically(self):
        self.check([0, 0, 0, 9, 0, 0, 0], 3, [0, 3, 3, 3, 0])

    def test_even_window_on_constant_series(self):
        result = list(series.moving_average([3.0] * 10, 4))
        # Edge values may be treated in any way, so look at the middle only.
        self.assertGreater(len(result), 4)
        self.assertAlmostEqual(result[len(result) // 2], 3.0)

    def test_input_is_not_modified(self):
        values = [1, 2, 6, 4, 11]
        series.moving_average(values, 3)
        self.assertEqual(values, [1, 2, 6, 4, 11])


class CircularMeanTests(unittest.TestCase):
    def assertAngle(self, angles, expected):
        got = series.circular_mean(angles)
        difference = (got - expected + 180) % 360 - 180
        self.assertAlmostEqual(difference, 0, places=6,
                               msg=f"{angles}: got {got}, want {expected}")

    def test_single_angle(self):
        for angle in (0, 45, 135, 225, 315):
            with self.subTest(angle=angle):
                self.assertAngle([angle], angle)

    def test_simple_pair(self):
        self.assertAngle([80, 100], 90)

    def test_wraps_through_zero(self):
        self.assertAngle([350, 10], 0)
        self.assertAngle([340, 350, 30], vector_direction([340, 350, 30]))

    def test_wraps_through_180(self):
        self.assertAngle([170, -170], 180)

    def test_angles_outside_one_turn(self):
        self.assertAngle([730, -340], 15)

    def test_is_vector_mean_not_arithmetic_mean_or_median(self):
        # The vector sum of 0, 0 and 90 degrees is (2, 1).
        self.assertAngle([0, 0, 90], math.degrees(math.atan2(1, 2)))


class HalfLifeTests(unittest.TestCase):
    @staticmethod
    def decay(times, half, start=1000.0):
        return [start * 2 ** (-t / half) for t in times]

    def check(self, times, counts, expected):
        got = series.half_life(times, counts)
        self.assertTrue(math.isclose(got, expected, rel_tol=1e-4),
                        f"got {got}, want {expected}")

    def test_halving_each_unit(self):
        self.check([0, 1, 2, 3], [800, 400, 200, 100], 1)

    def test_various_half_lives(self):
        times = [0, 1, 2, 3, 4, 5]
        for half in (0.5, 2.5, 40.0):
            with self.subTest(half=half):
                self.check(times, self.decay(times, half), half)

    def test_uneven_times_not_starting_at_zero(self):
        times = [10, 11, 14, 20, 31]
        self.check(times, self.decay(times, 7), 7)

    def test_result_follows_time_unit(self):
        hours = [0, 1, 2, 4]
        counts = self.decay(hours, 3)
        self.check([60 * t for t in hours], counts, 180)

    def test_small_counts(self):
        times = [0, 1, 2, 3]
        self.check(times, self.decay(times, 2, start=0.01), 2)

    def test_fit_uses_interior_points(self):
        # Both series share their end points. A fit must tell them apart.
        times = [0, 1, 2, 3, 4]
        low = series.half_life(times, [1000, 300, 150, 90, 62.5])
        high = series.half_life(times, [1000, 800, 600, 300, 62.5])
        self.assertNotAlmostEqual(low, high, places=3)


class AutocorrelationTests(unittest.TestCase):
    def test_lag_zero_is_one(self):
        self.assertAlmostEqual(
            series.autocorrelation([2, 7, 1, 8, 2, 8], 0), 1)

    def test_matches_a_usual_estimator(self):
        x = [2, 7, 1, 8, 2, 8, 1, 8, 2, 9]
        for lag in (1, 2, 3):
            with self.subTest(lag=lag):
                got = series.autocorrelation(x, lag)
                options = usual_autocorrelations(x, lag)
                self.assertTrue(
                    any(math.isclose(got, o, abs_tol=1e-9) for o in options),
                    f"got {got}, want one of {options}")

    def test_alternating_series(self):
        x = [1, -1] * 100
        self.assertAlmostEqual(series.autocorrelation(x, 1), -1, delta=0.02)
        self.assertAlmostEqual(series.autocorrelation(x, 2), 1, delta=0.02)

    def test_unchanged_by_shift_and_scale(self):
        x = [2, 7, 1, 8, 2, 8, 1, 8]
        moved = [3 * v + 1000 for v in x]
        self.assertAlmostEqual(series.autocorrelation(x, 2),
                               series.autocorrelation(moved, 2))

    def test_input_is_not_modified(self):
        x = [2, 7, 1, 8]
        series.autocorrelation(x, 1)
        self.assertEqual(x, [2, 7, 1, 8])


if __name__ == "__main__":
    unittest.main()
