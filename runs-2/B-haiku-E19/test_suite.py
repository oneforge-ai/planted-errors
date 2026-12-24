"""Tests for series.py, based on the function descriptions in DESCRIPTION.md.

Where DESCRIPTION.md leaves a convention open, the tests check properties that
any reasonable implementation should satisfy. The few exact-value checks state
their convention in the test docstring.
"""

import math
import unittest

import series


def circular_distance(a_deg, b_deg):
    """Smallest absolute angle between two directions, in degrees (0..180)."""
    return abs((a_deg - b_deg + 180.0) % 360.0 - 180.0)


def contains_contiguous(haystack, needle, tol=1e-9):
    """True if `needle` appears as a consecutive run inside `haystack`."""
    n = len(needle)
    for start in range(len(haystack) - n + 1):
        if all(abs(haystack[start + i] - needle[i]) <= tol for i in range(n)):
            return True
    return False


class TestMovingAverage(unittest.TestCase):

    def test_window_one_returns_values_unchanged(self):
        values = [1.0, -2.5, 3.0, 7.25, 0.0]
        result = list(series.moving_average(values, 1))
        self.assertEqual(len(result), len(values))
        for got, want in zip(result, values):
            self.assertAlmostEqual(got, want, places=9)

    def test_constant_series_gives_same_constant(self):
        values = [4.0] * 12
        for window in (3, 5):
            with self.subTest(window=window):
                result = list(series.moving_average(values, window))
                self.assertTrue(len(result) > 0)
                for got in result:
                    self.assertAlmostEqual(got, 4.0, places=9)

    def test_odd_window_centred_values_on_simple_series(self):
        # Centred window of 3 on [1,2,3,4,5] gives 2, 3, 4 at the interior
        # points. Output may be the valid-only length (n - w + 1) or the full
        # length (n); the interior values must appear either way.
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = list(series.moving_average(values, 3))
        self.assertIn(len(result), (len(values), len(values) - 3 + 1))
        self.assertTrue(contains_contiguous(result, [2.0, 3.0, 4.0]), result)

    def test_centred_on_linear_series_window_five(self):
        # Centred mean of a linear series equals the centre point. For window 5
        # the interior outputs are 2, 3, ..., 7 on values 0..9.
        values = [float(i) for i in range(10)]
        result = list(series.moving_average(values, 5))
        self.assertIn(len(result), (len(values), len(values) - 5 + 1))
        self.assertTrue(
            contains_contiguous(result, [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]), result
        )

    def test_spike_is_spread_symmetrically_in_full_length_output(self):
        # A single spike in the middle of a flat series, window 3, full-length
        # output: the three outputs around the spike are all spike/3.
        values = [0.0, 0.0, 0.0, 9.0, 0.0, 0.0, 0.0]
        result = list(series.moving_average(values, 3))
        if len(result) == len(values):
            self.assertAlmostEqual(result[2], 3.0, places=9)
            self.assertAlmostEqual(result[3], 3.0, places=9)
            self.assertAlmostEqual(result[4], 3.0, places=9)
            self.assertAlmostEqual(result[0], 0.0, places=9)
            self.assertAlmostEqual(result[6], 0.0, places=9)
        else:
            # Valid-only output: the spike is at index 3, so the centred window
            # for output j is values[j:j+3] and the spike sits in outputs 1..3.
            self.assertEqual(len(result), len(values) - 2)
            self.assertAlmostEqual(result[1], 3.0, places=9)
            self.assertAlmostEqual(result[2], 3.0, places=9)
            self.assertAlmostEqual(result[3], 3.0, places=9)
            self.assertAlmostEqual(result[0], 0.0, places=9)
            self.assertAlmostEqual(result[4], 0.0, places=9)


class TestCircularMean(unittest.TestCase):

    def assertSameDirection(self, got, want_deg, tol=1e-6):
        d = circular_distance(got, want_deg)
        self.assertLessEqual(d, tol, f"got {got}, want {want_deg} (distance {d})")

    def test_identical_angles(self):
        self.assertSameDirection(series.circular_mean([0.0, 0.0, 0.0]), 0.0)
        self.assertSameDirection(series.circular_mean([90.0, 90.0]), 90.0)

    def test_wraparound_across_zero(self):
        # Arithmetic mean of 350 and 10 is 180; circular mean is 0.
        self.assertSameDirection(series.circular_mean([350.0, 10.0]), 0.0)
        self.assertSameDirection(series.circular_mean([-10.0, 10.0]), 0.0)

    def test_wraparound_across_north_of_180(self):
        self.assertSameDirection(series.circular_mean([170.0, 190.0]), 180.0)

    def test_simple_cluster(self):
        self.assertSameDirection(series.circular_mean([10.0, 20.0, 30.0]), 20.0)

    def test_angles_outside_zero_to_360(self):
        self.assertSameDirection(series.circular_mean([361.0, 1.0]), 1.0)
        self.assertSameDirection(series.circular_mean([-350.0, 10.0]), 20.0)

    def test_rotation_equivariance(self):
        angles = [15.0, 40.0, 55.0]
        base = series.circular_mean(angles)
        for shift in (30.0, 123.0, -200.0):
            with self.subTest(shift=shift):
                shifted = series.circular_mean([a + shift for a in angles])
                self.assertSameDirection(shifted, base + shift)


class TestHalfLife(unittest.TestCase):

    def make_counts(self, times, start, half_life):
        return [start * 0.5 ** (t / half_life) for t in times]

    def test_exact_decay_recovers_half_life(self):
        times = [float(t) for t in range(0, 21)]
        counts = self.make_counts(times, 100.0, 5.0)
        self.assertAlmostEqual(series.half_life(times, counts), 5.0, delta=1e-3)

    def test_different_half_life_and_start(self):
        times = [float(t) for t in range(10, 31)]
        counts = self.make_counts(times, 50.0, 2.5)
        self.assertAlmostEqual(series.half_life(times, counts), 2.5, delta=1e-3)

    def test_independent_of_count_scale(self):
        times = [float(t) for t in range(0, 15)]
        counts = self.make_counts(times, 1.0, 4.0)
        base = series.half_life(times, counts)
        scaled = series.half_life(times, [7.0 * c for c in counts])
        self.assertAlmostEqual(scaled, base, delta=1e-6)

    def test_result_is_in_units_of_times(self):
        # Converting time from minutes to seconds multiplies the half-life by 60.
        times = [float(t) for t in range(0, 21)]
        counts = self.make_counts(times, 100.0, 5.0)
        times_sec = [60.0 * t for t in times]
        self.assertAlmostEqual(
            series.half_life(times_sec, counts), 5.0 * 60.0, delta=1e-2
        )


class TestAutocorrelation(unittest.TestCase):

    def test_lag_zero_is_one(self):
        values = [1.0, 3.0, 2.0, 5.0, 4.0, 6.0]
        self.assertAlmostEqual(series.autocorrelation(values, 0), 1.0, places=9)

    def test_reference_value_biased_estimator(self):
        # Convention: r(k) = sum_t d_t d_{t+k} / sum_t d_t^2, with d = x - mean.
        # For [1,2,3,4,5]: d = [-2,-1,0,1,2], sum d^2 = 10.
        #   lag 1: (2 + 0 + 0 + 2) / 10 = 0.4
        #   lag 2: (0 + -1 + 0) / 10 = -0.1
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertAlmostEqual(series.autocorrelation(values, 1), 0.4, places=9)
        self.assertAlmostEqual(series.autocorrelation(values, 2), -0.1, places=9)

    def test_alternating_series_sign_flips_with_lag(self):
        values = [1.0, -1.0] * 10
        self.assertLess(series.autocorrelation(values, 1), -0.5)
        self.assertGreater(series.autocorrelation(values, 2), 0.5)

    def test_periodic_series_peaks_at_period(self):
        n = 100
        period = 10
        values = [math.sin(2 * math.pi * t / period) for t in range(n)]
        self.assertLess(series.autocorrelation(values, 5), -0.5)
        self.assertGreater(series.autocorrelation(values, 10), 0.5)

    def test_bounded_by_one_in_magnitude(self):
        values = [0.3, -1.2, 2.5, 0.7, -0.4, 1.9, -2.2, 0.1, 1.1, -0.6]
        for lag in range(0, 6):
            with self.subTest(lag=lag):
                r = series.autocorrelation(values, lag)
                self.assertLessEqual(abs(r), 1.0 + 1e-9)

    def test_invariant_to_shift_and_scale(self):
        values = [1.0, 3.0, 2.0, 5.0, 4.0, 6.0, 2.5]
        transformed = [10.0 * v - 7.0 for v in values]
        for lag in (1, 2, 3):
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation(transformed, lag),
                    series.autocorrelation(values, lag),
                    places=9,
                )


if __name__ == "__main__":
    unittest.main()
