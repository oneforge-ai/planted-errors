"""Tests of the four modules against DESCRIPTION.md.

Run with: python3 -m unittest test_suite

The expected values are worked out by hand from the description, not copied
from the output of the code.
"""
import math
import unittest

import integrate
import series
import table_stats
import units


class SeqTestCase(unittest.TestCase):
    def assertSeqClose(self, actual, expected):
        """Compare sequences of numbers that can contain None."""
        self.assertEqual(len(actual), len(expected), actual)
        for a, e in zip(actual, expected):
            if e is None:
                self.assertIsNone(a, actual)
            else:
                self.assertIsNotNone(a, actual)
                self.assertAlmostEqual(a, e, msg=actual)


# units.py

class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        for t_c, kelvin in [(0, 273.15), (25, 298.15), (100, 373.15),
                            (-40, 233.15), (-273.15, 0)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin)


class FahrenheitChangeTest(unittest.TestCase):
    def test_difference_has_no_offset(self):
        for delta_f, delta_c in [(0, 0), (9, 5), (18, 10), (-9, -5),
                                 (32, 160 / 9)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c)


class PpmTest(unittest.TestCase):
    # Molar volumes of an ideal gas at 101.325 kPa, in L/mol.
    AT_25_C = 24.4654
    AT_0_C = 22.41397

    def assertRel(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-4),
                        "%r != %r" % (actual, expected))

    def test_default_state(self):
        self.assertRel(units.ppm_to_mg_per_m3(1.0, 28.01), 28.01 / self.AT_25_C)

    def test_proportional_to_ppm(self):
        self.assertRel(units.ppm_to_mg_per_m3(400, 44.01),
                       400 * 44.01 / self.AT_25_C)

    def test_temperature(self):
        self.assertRel(units.ppm_to_mg_per_m3(2, 48.0, t_c=0),
                       2 * 48.0 / self.AT_0_C)

    def test_pressure_in_kpa(self):
        self.assertRel(units.ppm_to_mg_per_m3(2, 48.0, p_kpa=50.0),
                       2 * 48.0 / self.AT_25_C * 50.0 / 101.325)

    def test_positional_order_of_state(self):
        self.assertRel(units.ppm_to_mg_per_m3(1, 48.0, 0.0, 202.65),
                       2 * 48.0 / self.AT_0_C)


class WindTest(SeqTestCase):
    def test_cardinal_directions(self):
        # direction that the wind blows from, then (u, v)
        cases = [(0, (0, -10)), (90, (-10, 0)), (180, (0, 10)),
                 (270, (10, 0)), (360, (0, -10))]
        for direction, expected in cases:
            with self.subTest(direction=direction):
                self.assertSeqClose(
                    units.wind_components(10, direction), expected)

    def test_oblique_direction(self):
        # From 30 degrees: the two components have different sizes.
        self.assertSeqClose(units.wind_components(10, 30),
                            (-5.0, -5.0 * math.sqrt(3)))

    def test_calm(self):
        self.assertSeqClose(units.wind_components(0, 123), (0, 0))


class ActivityTest(unittest.TestCase):
    def test_no_time(self):
        self.assertAlmostEqual(units.activity_after(800, 6, 0), 800)

    def test_minutes_against_hours(self):
        self.assertAlmostEqual(units.activity_after(800, 2, 120), 400)
        self.assertAlmostEqual(units.activity_after(800, 2, 360), 100)

    def test_part_of_a_half_life(self):
        self.assertAlmostEqual(units.activity_after(800, 1, 30),
                               800 / math.sqrt(2))


# integrate.py

class TrapezoidTest(unittest.TestCase):
    def test_unequal_steps(self):
        # areas 1 + 8 + 9
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 3, 6], [0, 2, 6, 0]), 18)

    def test_negative_values(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2, 4], [-1, -3, 1]), -6)

    def test_missing_inner_point_is_bridged(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 3], [2, None, 8]), 15)

    def test_missing_end_points_are_dropped(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 3, 7], [None, 2, 4, None]), 6)

    def test_zero_is_not_missing(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2)

    def test_decreasing_x_changes_sign(self):
        self.assertAlmostEqual(
            integrate.trapezoid([6, 3, 1, 0], [0, 6, 2, 0]), -18)


class MeanBetweenTest(unittest.TestCase):
    X = [0, 1, 3, 6]
    Y = [0, 2, 6, 0]

    def mean(self, start, end):
        return integrate.mean_between(self.X, self.Y, start, end)

    def test_whole_range(self):
        self.assertAlmostEqual(self.mean(0, 6), 3)

    def test_interpolated_ends(self):
        # y(0.5) = 1, y(4) = 4; areas 0.75 + 8 + 5
        self.assertAlmostEqual(self.mean(0.5, 4), 13.75 / 3.5)

    def test_both_ends_in_one_segment(self):
        self.assertAlmostEqual(self.mean(1.5, 2.5), 4)

    def test_ends_on_data_points(self):
        self.assertAlmostEqual(self.mean(1, 3), 4)

    def test_missing_point_is_bridged(self):
        # The line from (0, 0) to (4, 8) has mean 4 between 1 and 3.
        self.assertAlmostEqual(
            integrate.mean_between([0, 2, 4], [0, None, 8], 1, 3), 4)

    def test_outside_of_the_data(self):
        for start, end in [(-1, 3), (1, 7), (-1, 7), (7, 8), (-3, -2)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    self.mean(start, end)


# table_stats.py

class ColumnMeansTest(SeqTestCase):
    def test_complete_table(self):
        self.assertSeqClose(
            table_stats.column_means([[1, 10], [2, 20], [6, 60]]), [3, 30])

    def test_missing_values_are_not_counted(self):
        table = [[1, None, None], [None, 4, None], [5, 8, None]]
        self.assertSeqClose(table_stats.column_means(table), [3, 6, None])

    def test_zero_is_not_missing(self):
        self.assertSeqClose(
            table_stats.column_means([[0], [None], [4]]), [2])


class VarianceTest(unittest.TestCase):
    # mean 5, sum of squared deviations 32, n = 8
    DATA = [2, 4, 4, 4, 5, 5, 7, 9]
    GAPS = [None, 2, 4, 4, None, 4, 5, 5, 7, 9, None]

    def test_unbiased_variance(self):
        self.assertAlmostEqual(table_stats.sample_variance(self.DATA), 32 / 7)

    def test_variance_ignores_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance(self.GAPS), 32 / 7)

    def test_variance_counts_zero(self):
        self.assertAlmostEqual(table_stats.sample_variance([0, 2, 4]), 4)

    def test_standard_error(self):
        self.assertAlmostEqual(table_stats.standard_error(self.DATA),
                               math.sqrt(4 / 7))

    def test_standard_error_ignores_missing(self):
        self.assertAlmostEqual(table_stats.standard_error(self.GAPS),
                               math.sqrt(4 / 7))


class WelchTest(SeqTestCase):
    # means 3 and 4, variances 2.5 and 4, sizes 5 and 3
    A = [1, 2, 3, 4, 5]
    B = [2, 4, 6]
    T = -1 / math.sqrt(11 / 6)
    DF = 484 / 137

    def test_unequal_variances_and_sizes(self):
        self.assertSeqClose(table_stats.welch_t(self.A, self.B),
                            (self.T, self.DF))

    def test_swapped_samples(self):
        self.assertSeqClose(table_stats.welch_t(self.B, self.A),
                            (-self.T, self.DF))

    def test_missing_values_are_ignored(self):
        self.assertSeqClose(
            table_stats.welch_t([None] + self.A, self.B + [None, None]),
            (self.T, self.DF))


class PearsonTest(unittest.TestCase):
    def test_partial_correlation(self):
        self.assertAlmostEqual(
            table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_perfect_lines(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [12, 14, 16]), 1)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [5, 3, 1]), -1)

    def test_only_complete_rows_count(self):
        x = [1, 100, 2, 3, None, 4, None]
        y = [1, None, 3, 2, -50, 4, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)


# series.py

class MovingAverageTest(SeqTestCase):
    VALUES = [1, 2, 6, 4, 10, 7]

    def test_window_of_three(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 3),
                            [None, 3, 4, 20 / 3, 7, None])

    def test_window_of_five(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 5),
                            [None, None, 4.6, 5.8, None, None])

    def test_window_of_one(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 1), self.VALUES)

    def test_window_as_long_as_input(self):
        self.assertSeqClose(series.moving_average([1, 2, 6], 3),
                            [None, 3, None])

    def test_window_longer_than_input(self):
        self.assertSeqClose(series.moving_average([1, 2, 6], 5),
                            [None, None, None])


class CircularMeanTest(unittest.TestCase):
    def assertDirection(self, angles, expected):
        result = series.circular_mean(angles)
        self.assertGreaterEqual(result, 0)
        self.assertLess(result, 360)
        # distance on the circle, so that 359.9999999 matches 0
        self.assertAlmostEqual((result - expected + 180) % 360 - 180, 0,
                               msg="%r gave %r" % (angles, result))

    def test_mean_of_close_angles(self):
        self.assertDirection([80, 100], 90)
        # the sum of the unit vectors is (cos, sin) = (0, 2)
        self.assertDirection([30, 150], 90)

    def test_mean_of_vectors_not_of_numbers(self):
        # vectors (1, 0), (1, 0), (0, 1): atan(1/2), not 30 degrees
        self.assertDirection([0, 0, 90], math.degrees(math.atan(0.5)))

    def test_across_north(self):
        self.assertDirection([350, 10], 0)
        self.assertDirection([340, 0], 350)

    def test_result_is_not_negative(self):
        self.assertDirection([260, 280], 270)

    def test_input_outside_of_one_turn(self):
        self.assertDirection([-90], 270)
        self.assertDirection([450], 90)

    def test_tiny_negative_angle_is_not_360(self):
        self.assertDirection([-1e-15], 0)


class HalfLifeTest(unittest.TestCase):
    def test_exact_decay_with_unequal_steps(self):
        times = [0, 1, 4, 9]
        counts = [1000 * 0.5 ** (t / 3) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 3)

    def test_unit_of_times(self):
        self.assertAlmostEqual(
            series.half_life([0, 90, 180], [400, 200, 100]), 90)

    def test_times_need_not_start_at_zero(self):
        self.assertAlmostEqual(
            series.half_life([10, 12, 14], [80, 40, 20]), 2)

    def test_least_squares_line_of_noisy_data(self):
        # ln(counts) = 6, 3, 2, 2: the least-squares slope is -1.3
        counts = [math.exp(v) for v in (6, 3, 2, 2)]
        self.assertAlmostEqual(series.half_life([0, 1, 2, 3], counts),
                               math.log(2) / 1.3)


class AutocorrelationTest(unittest.TestCase):
    # deviations -2 -1 0 1 2, sum of squares 10
    VALUES = [1, 2, 3, 4, 5]

    def test_lags(self):
        for lag, expected in enumerate([1.0, 0.4, -0.1, -0.4, -0.4]):
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation(self.VALUES, lag), expected)


if __name__ == "__main__":
    unittest.main()
