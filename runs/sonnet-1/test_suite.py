"""Tests of the four modules against DESCRIPTION.md.

Expected values are worked out by hand from the description.
Run with: python3 -m unittest test_suite
"""
import math
import unittest

import integrate
import series
import table_stats
import units


class SequenceCase(unittest.TestCase):
    def assertSequenceClose(self, actual, expected):
        """Compare number by number; None must be exactly where expected."""
        self.assertEqual(len(actual), len(expected), actual)
        for i, (a, e) in enumerate(zip(actual, expected)):
            if e is None:
                self.assertIsNone(a, f"index {i} of {actual}")
            else:
                self.assertIsNotNone(a, f"index {i} of {actual}")
                self.assertAlmostEqual(a, e, msg=f"index {i} of {actual}")


class UnitsTest(SequenceCase):
    def test_celsius_to_kelvin(self):
        for t_c, kelvin in [(0.0, 273.15), (25.0, 298.15), (-273.15, 0.0)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin)

    def test_fahrenheit_difference_has_no_offset(self):
        for delta_f, delta_c in [(0.0, 0.0), (9.0, 5.0), (32.0, 160.0 / 9.0),
                                 (-18.0, -10.0)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c)

    # The molar volume of an ideal gas at 101.325 kPa is 24.4654 L/mol at
    # 25 degrees Celsius and 22.4140 L/mol at 0 degrees Celsius.
    def test_ppm_default_state(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(10.0, 28.01),
                               10.0 * 28.01 / 24.4654, places=4)

    def test_ppm_other_temperature(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(10.0, 28.01, t_c=0.0),
                               10.0 * 28.01 / 22.4140, places=4)

    def test_ppm_other_pressure(self):
        # Half the pressure gives half the mass in the same volume.
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(10.0, 28.01, p_kpa=101.325 / 2),
            10.0 * 28.01 / 24.4654 / 2, places=4)

    def test_wind_direction_is_where_the_wind_comes_from(self):
        half_root_3 = math.sqrt(3.0) / 2.0
        cases = [
            (0.0, (0.0, -10.0)),    # from the north
            (90.0, (-10.0, 0.0)),   # from the east
            (180.0, (0.0, 10.0)),   # from the south
            (270.0, (10.0, 0.0)),   # from the west
            (30.0, (-5.0, -10.0 * half_root_3)),
        ]
        for direction, expected in cases:
            with self.subTest(direction=direction):
                self.assertSequenceClose(
                    units.wind_components(10.0, direction), expected)

    def test_activity_after(self):
        # Half-life of 6 h, elapsed time in minutes.
        for minutes, activity in [(0.0, 1000.0), (180.0, 1000.0 / math.sqrt(2)),
                                  (360.0, 500.0), (720.0, 250.0)]:
            with self.subTest(minutes=minutes):
                self.assertAlmostEqual(
                    units.activity_after(1000.0, 6.0, minutes), activity)


class TrapezoidTest(unittest.TestCase):
    def test_uneven_steps(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 4], [2, 4, 10]), 24.0)

    def test_missing_point_is_bridged(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 4], [2, None, 14]), 32.0)

    def test_missing_points_at_the_ends_are_dropped(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 3, 7], [None, 2, 4, None]), 6.0)

    def test_decreasing_x_changes_the_sign(self):
        self.assertAlmostEqual(
            integrate.trapezoid([4, 1, 0], [10, 4, 2]), -24.0)

    def test_negative_y(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [-3, -5]), -8.0)


class MeanBetweenTest(unittest.TestCase):
    X = [0, 2, 6]
    Y = [0, 4, 8]

    def check(self, start, end, expected, x=None, y=None):
        result = integrate.mean_between(
            self.X if x is None else x, self.Y if y is None else y, start, end)
        self.assertAlmostEqual(result, expected)

    def test_all_of_the_data(self):
        self.check(0, 6, 28.0 / 6.0)

    def test_limits_between_points(self):
        self.check(1, 4, 13.0 / 3.0)

    def test_limits_inside_one_step(self):
        self.check(3, 5, 6.0)

    def test_missing_point_is_bridged(self):
        self.check(1, 3, 8.0, x=[0, 1, 4], y=[2, None, 14])

    def test_start_or_end_outside_of_the_data(self):
        for start, end in [(-1, 3), (1, 7), (-1, 7), (7, 8), (-3, -2)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between(self.X, self.Y, start, end)


class TableStatsTest(SequenceCase):
    def test_column_means_ignore_missing_values(self):
        table = [[1, None, None],
                 [3, 4, None],
                 [None, 8, None]]
        self.assertSequenceClose(
            table_stats.column_means(table), [2.0, 6.0, None])

    def test_column_means_count_zeros(self):
        self.assertSequenceClose(
            table_stats.column_means([[0, 0], [4, 0]]), [2.0, 0.0])

    def test_sample_variance_is_unbiased(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([2, 4, 4, 4, 5, 5, 7, 9]), 32.0 / 7.0)

    def test_sample_variance_ignores_missing_values(self):
        self.assertAlmostEqual(
            table_stats.sample_variance([None, 1, None, 3, 5]), 4.0)

    def test_sample_variance_counts_zeros(self):
        self.assertAlmostEqual(table_stats.sample_variance([0, 2, 4]), 4.0)

    def test_standard_error(self):
        self.assertAlmostEqual(
            table_stats.standard_error([2, 4, 4, 4, 5, 5, 7, 9]),
            math.sqrt(4.0 / 7.0))

    def test_standard_error_does_not_count_missing_values(self):
        self.assertAlmostEqual(
            table_stats.standard_error([1, None, 3, 5, None]),
            math.sqrt(4.0 / 3.0))

    def test_welch_t(self):
        # Unequal sizes and variances: means 2.5 and 6, variances 5/3 and 16.
        expected = (-7.0 / math.sqrt(23.0), 14283.0 / 6169.0)
        self.assertSequenceClose(
            table_stats.welch_t([1, 2, 3, 4], [2, 6, 10]), expected)
        self.assertSequenceClose(
            table_stats.welch_t([1, None, 2, 3, 4], [None, 2, 6, 10, None]),
            expected)

    def test_pearson(self):
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 5, 4, 5]
        self.assertAlmostEqual(table_stats.pearson(x, y), math.sqrt(0.6))
        self.assertAlmostEqual(
            table_stats.pearson(x, [-v for v in y]), -math.sqrt(0.6))

    def test_pearson_uses_only_complete_rows(self):
        x = [1, 2, None, 3, 4, 100, 5]
        y = [2, 4, 100, 5, 4, None, 5]
        self.assertAlmostEqual(table_stats.pearson(x, y), math.sqrt(0.6))


class MovingAverageTest(SequenceCase):
    VALUES = [1, 2, 6, 4, 10]

    def test_windows(self):
        cases = [
            (1, [1, 2, 6, 4, 10]),
            (3, [None, 3.0, 4.0, 20.0 / 3.0, None]),
            (5, [None, None, 4.6, None, None]),
            (7, [None] * 5),
        ]
        for window, expected in cases:
            with self.subTest(window=window):
                self.assertSequenceClose(
                    series.moving_average(self.VALUES, window), expected)


class CircularMeanTest(unittest.TestCase):
    def check(self, angles, expected):
        result = series.circular_mean(angles)
        self.assertGreaterEqual(result, 0.0)
        self.assertLess(result, 360.0)
        # Distance on the circle, so that 359.9999999 is close to 0.
        difference = (result - expected + 180.0) % 360.0 - 180.0
        self.assertAlmostEqual(difference, 0.0, msg=f"{angles} gave {result}")

    def test_directions(self):
        cases = [
            ([80, 100], 90.0),
            ([350, 30], 10.0),
            ([350, 10], 0.0),
            ([330, 350], 340.0),
            ([-90], 270.0),
            ([370, 750], 20.0),
            ([0, 0, 90], math.degrees(math.atan(0.5))),
        ]
        for angles, expected in cases:
            with self.subTest(angles=angles):
                self.check(angles, expected)

    def test_tiny_negative_angle_does_not_give_360(self):
        self.check([-1e-15], 0.0)


class HalfLifeTest(unittest.TestCase):
    def test_exact_decay_in_the_unit_of_times(self):
        counts = [800, 400, 200, 100]
        self.assertAlmostEqual(series.half_life([0, 3, 6, 9], counts), 3.0)
        self.assertAlmostEqual(
            series.half_life([0, 180, 360, 540], counts), 180.0)

    def test_least_squares_line_through_the_logarithms(self):
        # Logarithms 6, 3, 1 at times 0, 1, 5: the slope is -6/7. The points
        # are not on one line, so a fit of two points gives another result.
        counts = [math.exp(6), math.exp(3), math.exp(1)]
        self.assertAlmostEqual(
            series.half_life([0, 1, 5], counts), math.log(2) * 7.0 / 6.0)


class AutocorrelationTest(unittest.TestCase):
    def test_lags(self):
        # Deviations -2..2, sum of squares 10.
        for lag, expected in [(0, 1.0), (1, 0.4), (2, -0.1), (4, -0.4)]:
            with self.subTest(lag=lag):
                self.assertAlmostEqual(
                    series.autocorrelation([1, 2, 3, 4, 5], lag), expected)


if __name__ == "__main__":
    unittest.main()
