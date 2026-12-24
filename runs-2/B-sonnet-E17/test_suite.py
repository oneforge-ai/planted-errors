"""Tests for series.py, written from DESCRIPTION.md.

The description does not fix every convention. Assumptions made here:

* moving_average returns either one item per input point (edge items may be
  anything) or only the positions where the full window fits. Edges are not
  tested. For an even window, the centre may be off by half a point.
* circular_mean may use any range: results are compared modulo 360.
* autocorrelation is the normalised, mean-removed coefficient (1 at lag 0).
  The n, n - lag and Pearson-of-overlap forms are all accepted.
* half_life returns a positive number for decaying counts.

Behaviour for invalid or degenerate input is unspecified and not tested.
"""

import math
import unittest

import series


def decay(times, half, amplitude=1000.0):
    return [amplitude * 0.5 ** (t / half) for t in times]


class MovingAverageTests(unittest.TestCase):
    def interior(self, values, window):
        """Return the outputs for the positions where the whole window fits."""
        result = list(series.moving_average(values, window))
        n = len(values)
        full = n - window + 1
        self.assertIn(len(result), (n, full))
        if len(result) == full:
            return result
        start = window // 2
        if window % 2:
            return result[start:start + full]
        # Even window: "same length" output may be shifted either way, so
        # keep only the positions that are interior under both choices.
        return result[start:start + full - 1]

    def assertSequenceClose(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for a, e in zip(actual, expected):
            self.assertAlmostEqual(a, e, places=9)

    def test_known_values_odd_window(self):
        self.assertSequenceClose(
            self.interior([1, 4, 2, 8, 5, 7], 3),
            [7 / 3, 14 / 3, 5, 20 / 3])

    def test_spike_is_spread_evenly(self):
        values = [0, 0, 0, 0, 10, 0, 0, 0, 0]
        self.assertSequenceClose(
            self.interior(values, 5), [2, 2, 2, 2, 2])
        self.assertSequenceClose(
            self.interior(values, 3), [0, 0, 10 / 3, 10 / 3, 10 / 3, 0, 0])

    def test_linear_series_is_unchanged(self):
        # A trailing or leading window in a same-length output fails here.
        self.assertSequenceClose(
            self.interior(list(range(10)), 5), [2, 3, 4, 5, 6, 7])

    def test_window_of_one_is_identity(self):
        values = [3.5, -1.0, 4.0, 0.0]
        self.assertSequenceClose(
            list(series.moving_average(values, 1)), values)

    def test_even_window_on_constant_series(self):
        result = self.interior([7.0] * 10, 4)
        self.assertSequenceClose(result, [7.0] * len(result))

    def test_even_window_is_centred(self):
        result = self.interior(list(range(12)), 4)
        # A "valid" output has 9 items and starts at position 1.5 (or at 2
        # if two windows are averaged). A same-length output is cut to 8
        # items starting at input position 2.
        if len(result) == 9:
            allowed = (1.5, 2.0)
        else:
            allowed = (1.5, 2.0, 2.5)
        self.assertTrue(
            any(math.isclose(result[0], a, abs_tol=1e-9) for a in allowed),
            result)
        self.assertSequenceClose(
            [b - a for a, b in zip(result, result[1:])],
            [1] * (len(result) - 1))

    def test_input_not_modified(self):
        values = [1, 4, 2, 8, 5]
        series.moving_average(values, 3)
        self.assertEqual(values, [1, 4, 2, 8, 5])


class CircularMeanTests(unittest.TestCase):
    def assertAngle(self, angles, expected):
        result = series.circular_mean(angles)
        difference = (result - expected + 180) % 360 - 180
        self.assertAlmostEqual(
            difference, 0, places=6,
            msg=f"{angles}: got {result}, expected {expected}")

    def test_single_angle(self):
        for angle in (0, 45, 135, 225, 315):
            with self.subTest(angle=angle):
                self.assertAngle([angle], angle)

    def test_simple_pair(self):
        self.assertAngle([80, 100], 90)

    def test_wraps_through_zero(self):
        self.assertAngle([350, 10], 0)
        self.assertAngle([355, 5, 15], 5)

    def test_wraps_through_180(self):
        self.assertAngle([170, -170], 180)

    def test_is_direction_of_vector_sum(self):
        # The arithmetic mean would be 30.
        self.assertAngle([0, 0, 90], math.degrees(math.atan2(1, 2)))

    def test_full_turns_are_ignored(self):
        self.assertAngle([370, -340, 750], 20)


class HalfLifeTests(unittest.TestCase):
    def assertHalfLife(self, times, counts, expected, rel_tol=1e-6):
        result = series.half_life(times, counts)
        self.assertTrue(
            math.isclose(result, expected, rel_tol=rel_tol),
            f"got {result}, expected {expected}")

    def test_exact_decay(self):
        times = [0, 1, 2, 3, 4, 5]
        self.assertHalfLife(times, decay(times, 2.0), 2.0)

    def test_uneven_spacing(self):
        times = [0, 0.5, 2, 3, 7, 11]
        self.assertHalfLife(times, decay(times, 3.7), 3.7)

    def test_times_not_starting_at_zero(self):
        times = [100, 101, 103, 106, 110]
        counts = decay([t - 100 for t in times], 4.0)
        self.assertHalfLife(times, counts, 4.0)

    def test_result_is_in_unit_of_times(self):
        minutes = [0, 1, 2, 3, 4]
        counts = decay(minutes, 1.5)
        self.assertHalfLife([60 * t for t in minutes], counts, 90.0)

    def test_amplitude_does_not_matter(self):
        times = [0, 1, 2, 3, 4]
        for amplitude in (5.0, 1e7):
            with self.subTest(amplitude=amplitude):
                self.assertHalfLife(
                    times, decay(times, 2.5, amplitude), 2.5)

    def test_noisy_decay(self):
        times = list(range(10))
        noise = [1.02, 0.98, 1.01, 0.99, 1.0, 1.02, 0.98, 1.01, 0.99, 1.0]
        counts = [c * f for c, f in zip(decay(times, 3.0), noise)]
        # Loose: log-linear and least-squares fits differ slightly.
        self.assertHalfLife(times, counts, 3.0, rel_tol=0.03)

    def test_noisy_end_point_does_not_dominate(self):
        # An estimate from the first and last points alone gives about 2.56.
        times = list(range(10))
        counts = decay(times, 3.0)
        counts[-1] *= 0.7
        self.assertHalfLife(times, counts, 3.0, rel_tol=0.1)


class AutocorrelationTests(unittest.TestCase):
    sine = [math.sin(2 * math.pi * i / 20) for i in range(1000)]

    def test_lag_zero_is_one(self):
        self.assertAlmostEqual(
            series.autocorrelation([1, 4, 2, 8, 5, 7], 0), 1.0)

    def test_periodic_series(self):
        for lag, expected in ((5, 0), (10, -1), (20, 1)):
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation(self.sine, lag), expected,
                    delta=0.03)

    def test_short_series_matches_a_standard_estimator(self):
        result = series.autocorrelation([1, 2, 3, 4, 5], 1)
        # Divide by n, by n - lag, or Pearson correlation of the overlap.
        self.assertTrue(
            any(math.isclose(result, e, abs_tol=1e-9) for e in (0.4, 0.5, 1.0)),
            result)

    def test_offset_and_scale_do_not_matter(self):
        values = [1, 4, 2, 8, 5, 7, 3, 6]
        moved = [3 * v + 1000 for v in values]
        for lag in (1, 2, 3):
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation(moved, lag),
                    series.autocorrelation(values, lag))

    def test_input_not_modified(self):
        values = [1, 4, 2, 8, 5]
        series.autocorrelation(values, 1)
        self.assertEqual(values, [1, 4, 2, 8, 5])


if __name__ == "__main__":
    unittest.main()
