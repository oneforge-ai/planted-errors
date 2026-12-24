"""Unit tests for series.py, written from DESCRIPTION.md.

Where DESCRIPTION.md leaves a detail open (edge handling in moving_average,
the output range of circular_mean, normalisation in autocorrelation), the
tests accept any behaviour the description allows instead of guessing.
"""

import math
import unittest

import series


def _is_missing(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


class TestMovingAverage(unittest.TestCase):
    # Series chosen so that a centred window and a trailing window give
    # different results: a single spike at index 3.
    SPIKE = [0, 0, 0, 10, 0, 0, 0]

    def test_centred_window_values(self):
        result = list(series.moving_average(self.SPIKE, 3))
        third = 10 / 3
        expected_interior = [0, third, third, third, 0]  # indices 1..5
        if len(result) == len(self.SPIKE):
            # Same-length output: edges may be missing or partial.
            interior = result[1:-1]
            self.assertEqual(len(interior), len(expected_interior))
            for got, want in zip(interior, expected_interior):
                self.assertAlmostEqual(got, want, places=9)
        elif len(result) == len(self.SPIKE) - 3 + 1:
            # Valid-only output: entries align with centres 1..5.
            for got, want in zip(result, expected_interior):
                self.assertAlmostEqual(got, want, places=9)
        else:
            self.fail(f"unexpected output length {len(result)}")

    def test_window_one_is_identity(self):
        values = [3.0, -1.0, 4.5, 2.0]
        result = list(series.moving_average(values, 1))
        self.assertEqual(len(result), len(values))
        for got, want in zip(result, values):
            self.assertAlmostEqual(got, want, places=9)

    def test_constant_series_stays_constant(self):
        result = [x for x in series.moving_average([5.0] * 8, 3)
                  if not _is_missing(x)]
        self.assertTrue(result)
        for x in result:
            self.assertAlmostEqual(x, 5.0, places=9)

    def test_does_not_modify_input(self):
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        copy = list(values)
        series.moving_average(values, 3)
        self.assertEqual(values, copy)


class TestCircularMean(unittest.TestCase):
    @staticmethod
    def _circular_distance(a, b):
        """Smallest absolute difference between two angles in degrees."""
        d = (a - b) % 360.0
        return min(d, 360.0 - d)

    def assertSameDirection(self, got, want, places=7):
        self.assertLess(self._circular_distance(got, want), 10 ** -places,
                        f"{got} is not the same direction as {want}")

    def test_simple_mean(self):
        self.assertSameDirection(series.circular_mean([0, 90]), 45)

    def test_wraps_around_zero(self):
        # Arithmetic mean would give 180; the circular mean is 0.
        self.assertSameDirection(series.circular_mean([350, 10]), 0)

    def test_identical_angles(self):
        self.assertSameDirection(series.circular_mean([120, 120, 120]), 120)

    def test_single_angle(self):
        self.assertSameDirection(series.circular_mean([200]), 200)

    def test_equivalent_angles_give_same_result(self):
        a = series.circular_mean([10, 80, 30])
        b = series.circular_mean([370, -280, 30])
        self.assertSameDirection(a, b)


class TestHalfLife(unittest.TestCase):
    def test_exact_exponential_decay(self):
        times = list(range(11))
        counts = [100 * 0.5 ** (t / 3.0) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 3.0, places=6)

    def test_different_starting_amplitude(self):
        times = [0, 1, 2, 3, 4, 5, 6]
        counts = [7.0 * 0.5 ** t for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 1.0, places=6)

    def test_scaling_counts_does_not_change_half_life(self):
        times = [0, 2, 4, 6, 8]
        counts = [50 * 0.5 ** (t / 4.0) for t in times]
        scaled = [c * 1000 for c in counts]
        self.assertAlmostEqual(series.half_life(times, counts),
                               series.half_life(times, scaled), places=6)

    def test_half_life_is_in_units_of_times(self):
        # Multiplying every time by k multiplies the half-life by k.
        times = [0, 1, 2, 3, 4, 5]
        counts = [64 * 0.5 ** t for t in times]
        base = series.half_life(times, counts)
        scaled_times = [t * 60 for t in times]
        self.assertAlmostEqual(series.half_life(scaled_times, counts),
                               base * 60, places=5)


class TestAutocorrelation(unittest.TestCase):
    ALTERNATING = [1, -1] * 5  # n = 10

    def test_lag_zero_is_one(self):
        values = [1.0, 3.0, 2.0, 5.0, 4.0, 6.0]
        self.assertAlmostEqual(series.autocorrelation(values, 0), 1.0,
                               places=9)

    def test_alternating_series_lag_one_is_negative(self):
        # For this series the lag-1 value is -(n-1)/n = -0.9 with the usual
        # estimator; any reasonable estimator gives a clearly negative value.
        self.assertLess(series.autocorrelation(self.ALTERNATING, 1), -0.7)

    def test_alternating_series_lag_two_is_positive(self):
        self.assertGreater(series.autocorrelation(self.ALTERNATING, 2), 0.7)

    def test_invariant_to_offset(self):
        values = [1.0, 4.0, 2.0, 8.0, 5.0, 7.0, 3.0]
        shifted = [v + 100.0 for v in values]
        for lag in (1, 2, 3):
            self.assertAlmostEqual(series.autocorrelation(values, lag),
                                   series.autocorrelation(shifted, lag),
                                   places=9)

    def test_invariant_to_scale(self):
        values = [1.0, 4.0, 2.0, 8.0, 5.0, 7.0, 3.0]
        scaled = [v * 2.5 for v in values]
        for lag in (1, 2):
            self.assertAlmostEqual(series.autocorrelation(values, lag),
                                   series.autocorrelation(scaled, lag),
                                   places=9)

    def test_result_is_within_unit_interval(self):
        values = [0.3, -1.2, 2.5, 0.7, -0.4, 1.9, -2.2, 0.8]
        for lag in range(0, 5):
            r = series.autocorrelation(values, lag)
            self.assertLessEqual(abs(r), 1.0 + 1e-9)


if __name__ == "__main__":
    unittest.main()
