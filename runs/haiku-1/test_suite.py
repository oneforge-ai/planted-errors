"""Tests for the field-study modules, following DESCRIPTION.md.

Run from this folder with:  python3 -m unittest test_suite
"""
import math
import unittest

import integrate
import series
import table_stats
import units


def angular_gap(a, b):
    """Smallest difference between two directions in degrees."""
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


class TestUnits(unittest.TestCase):

    def test_celsius_to_kelvin(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15)
        self.assertAlmostEqual(units.celsius_to_kelvin(25), 298.15)
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0)

    def test_fahrenheit_change_is_a_difference_not_an_offset(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9), 5.0)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18), -10.0)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0), 0.0)

    def test_ppm_known_value_co2_at_0c(self):
        # 1 ppm of CO2 (44 g/mol) at 0 C and 101.325 kPa is about 1.963 mg/m3
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1, 44.0, t_c=0.0, p_kpa=101.325), 1.963, places=3)

    def test_ppm_formula_with_default_state(self):
        expected = 2.0 * 28.97 * 101.325 / (8.314462618 * 298.15)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(2.0, 28.97), expected, places=9)

    def test_ppm_is_proportional_to_ppm_and_pressure(self):
        base = units.ppm_to_mg_per_m3(1.0, 28.97)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(5.0, 28.97), 5 * base)
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 28.97, p_kpa=2 * 101.325), 2 * base)

    def test_ppm_is_inversely_proportional_to_absolute_temperature(self):
        cold = units.ppm_to_mg_per_m3(1.0, 28.97, t_c=0.0)
        warm = units.ppm_to_mg_per_m3(1.0, 28.97, t_c=25.0)
        self.assertAlmostEqual(cold / warm, 298.15 / 273.15)

    def test_wind_from_north_blows_south(self):
        u, v = units.wind_components(10.0, 0.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, -10.0)

    def test_wind_from_east_blows_west(self):
        u, v = units.wind_components(10.0, 90.0)
        self.assertAlmostEqual(u, -10.0)
        self.assertAlmostEqual(v, 0.0)

    def test_wind_from_south_and_west(self):
        u, v = units.wind_components(10.0, 180.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, 10.0)
        u, v = units.wind_components(10.0, 270.0)
        self.assertAlmostEqual(u, 10.0)
        self.assertAlmostEqual(v, 0.0)

    def test_wind_speed_is_preserved(self):
        for direction in (0, 33, 45, 123.4, 271, 359):
            u, v = units.wind_components(7.5, direction)
            self.assertAlmostEqual(math.hypot(u, v), 7.5)

    def test_activity_after_half_lives(self):
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 0), 100.0)
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 60), 50.0)
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 120), 25.0)

    def test_activity_after_uses_minutes_and_hours_correctly(self):
        # half-life 2 h; 120 min is one half-life
        self.assertAlmostEqual(units.activity_after(80.0, 2.0, 120), 40.0)
        # 30 min at half-life 1 h is 0.5 ** 0.5 of the start
        self.assertAlmostEqual(
            units.activity_after(1.0, 1.0, 30), 0.5 ** 0.5)


class TestIntegrate(unittest.TestCase):

    def test_trapezoid_equal_steps(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 0]), 1.0)

    def test_trapezoid_unequal_steps(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2, 3], [0, 4, 2]), 7.0)
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [1, 1, 1]), 3.0)

    def test_trapezoid_drops_missing_point_and_joins_neighbours(self):
        # points (0,0), (2,2), (3,2): 2 + 2
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [0, None, 2, 2]), 4.0)

    def test_trapezoid_reversed_x_gives_opposite_sign(self):
        forward = integrate.trapezoid([0, 1, 2, 3], [0, 1, 1, 0])
        backward = integrate.trapezoid([3, 2, 1, 0], [0, 1, 1, 0])
        self.assertAlmostEqual(forward, 2.0)
        self.assertAlmostEqual(backward, -forward)

    def test_mean_between_linear_curve(self):
        x = [0, 10]
        y = [0, 10]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 10), 5.0)
        self.assertAlmostEqual(integrate.mean_between(x, y, 2, 4), 3.0)

    def test_mean_between_constant_curve_with_interior_ends(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 5, 10], [7, 7, 7], 1.5, 8.2), 7.0)

    def test_mean_between_whole_range_with_interior_point(self):
        # trapezoid areas 0.5 + 2.5 + 6.5 = 9.5 over length 3
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, 1, 4, 9], 0, 3), 9.5 / 3)

    def test_mean_between_interpolates_both_ends(self):
        # curve (0.5,0.5), (1,1), (2,4), (2.5,6.5): area 5.5 over length 2
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, 1, 4, 9], 0.5, 2.5), 2.75)

    def test_mean_between_start_on_a_data_point(self):
        # curve (1,1), (2,4), (3,9): area 2.5 + 6.5 over length 2
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, 1, 4, 9], 1, 3), 4.5)

    def test_mean_between_skips_missing_point(self):
        # points (0,0), (2,4), (3,9): area 4 + 6.5 over length 3
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2, 3], [0, None, 4, 9], 0, 3), 10.5 / 3)

    def test_mean_between_outside_data_raises(self):
        x = [0, 1, 2, 3]
        y = [0, 1, 4, 9]
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, -1, 2)
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, 1, 3.5)


class TestTableStats(unittest.TestCase):

    def test_column_means_ignore_missing(self):
        table = [[1, None], [3, 4], [None, None]]
        self.assertEqual(table_stats.column_means(table), [2.0, 4.0])

    def test_column_with_no_value_gives_none(self):
        table = [[None, 1], [None, 2]]
        self.assertEqual(table_stats.column_means(table), [None, 1.5])

    def test_sample_variance_is_unbiased(self):
        # mean 5, sum of squares 32, divided by n - 1 = 7
        self.assertAlmostEqual(
            table_stats.sample_variance([2, 4, 4, 4, 5, 5, 7, 9]), 32 / 7)

    def test_sample_variance_ignores_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance([2, None, 4]), 2.0)

    def test_sample_variance_needs_two_values(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([1, None])

    def test_standard_error(self):
        # variance 2, n = 2: sqrt(2 / 2) = 1
        self.assertAlmostEqual(table_stats.standard_error([2, 4]), 1.0)
        self.assertAlmostEqual(table_stats.standard_error([2, None, 4]), 1.0)

    def test_welch_t_and_df(self):
        # means 2 and 4; variances 1 and 4; t = -2 / sqrt(5/3); df = 50/17
        t, df = table_stats.welch_t([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(t, -2 / math.sqrt(5 / 3), places=9)
        self.assertAlmostEqual(df, 50 / 17, places=9)

    def test_welch_t_ignores_missing(self):
        t1, df1 = table_stats.welch_t([1, 2, 3, None], [2, 4, 6])
        t2, df2 = table_stats.welch_t([1, 2, 3], [2, 4, 6])
        self.assertAlmostEqual(t1, t2)
        self.assertAlmostEqual(df1, df2)

    def test_pearson_perfect_correlation(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_pearson_known_value(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [1, 3, 2]), 0.5)

    def test_pearson_uses_only_rows_with_both_values(self):
        x = [1, 2, 3, 4, None]
        y = [1, 2, None, 4, 10]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0)

    def test_pearson_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2], [1, 2, 3])


class TestSeries(unittest.TestCase):

    def test_moving_average_centred(self):
        self.assertEqual(
            series.moving_average([1, 2, 3, 4, 5], 3), [None, 2, 3, 4, None])

    def test_moving_average_window_one_is_identity(self):
        self.assertEqual(series.moving_average([1, 2, 3], 1), [1, 2, 3])

    def test_moving_average_window_too_large_gives_all_none(self):
        self.assertEqual(
            series.moving_average([1, 2, 3, 4, 5], 5),
            [None, None, 3, None, None])

    def test_moving_average_rejects_even_or_bad_window(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], 2)
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], 0)

    def test_circular_mean_simple(self):
        self.assertAlmostEqual(series.circular_mean([10, 20, 30]), 20.0)
        self.assertAlmostEqual(series.circular_mean([90, 90]), 90.0)
        self.assertAlmostEqual(series.circular_mean([270]), 270.0)

    def test_circular_mean_across_north(self):
        self.assertLess(angular_gap(series.circular_mean([350, 10]), 0.0), 1e-9)
        self.assertLess(angular_gap(series.circular_mean([-30, -20]), 335.0), 1e-9)

    def test_circular_mean_range(self):
        for angles in ([10, 20, 30], [-30, -20], [0, 0, 0], [180, 200]):
            result = series.circular_mean(angles)
            self.assertGreaterEqual(result, 0.0)
            self.assertLess(result, 360.0)

    @unittest.expectedFailure
    def test_circular_mean_never_returns_360(self):
        # DESCRIPTION.md: "from 0 up to but not including 360". Currently
        # [350, 10] and [-1e-17] give exactly 360.0 (the % 360.0 rounds up),
        # so this is an expected failure. Remove the decorator once
        # series.circular_mean is fixed.
        for angles in ([350, 10], [-1e-17]):
            self.assertLess(series.circular_mean(angles), 360.0, angles)

    def test_half_life_exact_exponential(self):
        self.assertAlmostEqual(
            series.half_life([0, 1, 2, 3], [8, 4, 2, 1]), 1.0, places=9)

    def test_half_life_keeps_unit_of_times(self):
        self.assertAlmostEqual(
            series.half_life([0, 30, 60], [1.0, 0.5, 0.25]), 30.0, places=9)
        self.assertAlmostEqual(
            series.half_life([0, 5, 10, 15], [100, 50, 25, 12.5]), 5.0, places=9)

    def test_autocorrelation_known_values(self):
        values = [1, 2, 3, 4, 5]  # mean 3, sum of squared deviations 10
        self.assertAlmostEqual(series.autocorrelation(values, 0), 1.0)
        self.assertAlmostEqual(series.autocorrelation(values, 1), 0.4)
        self.assertAlmostEqual(series.autocorrelation(values, 2), -0.1)
        self.assertAlmostEqual(series.autocorrelation(values, 4), -0.4)

    def test_autocorrelation_bad_lag_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], -1)
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3], 3)


if __name__ == "__main__":
    unittest.main()
