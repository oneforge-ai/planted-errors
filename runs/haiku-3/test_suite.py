"""Tests for units, integrate, table_stats and series.

Each expected value is derived by hand from DESCRIPTION.md, not copied from
the code. Run from this folder with:  python3 -m unittest test_suite
"""
import math
import unittest

import integrate
import series
import table_stats
import units

R = 8.314462618  # J / (mol K), the gas constant used for the ppm conversion


class TestUnits(unittest.TestCase):

    def test_celsius_to_kelvin_known_points(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15, places=9)
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)
        self.assertAlmostEqual(units.celsius_to_kelvin(25), 298.15, places=9)

    def test_fahrenheit_change_is_a_difference_not_an_offset(self):
        # 9 F difference is 5 C difference; no 32 offset applies to differences
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9), 5.0, places=9)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18), -10.0, places=9)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0), 0.0, places=9)

    def test_ppm_default_state_is_25C_and_101_325_kPa(self):
        # CO at 1000 ppm, 28 g/mol, 25 C, 101.325 kPa: 1000e-6 * P/(R T) * M * 1000 mg/g
        expected = 1000 * 28.0 * 101.325 / (R * 298.15)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1000, 28.0), expected, places=9)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1000, 28.0), 1144.47, places=1)

    def test_ppm_is_linear_in_ppm_and_molar_mass(self):
        base = units.ppm_to_mg_per_m3(1, 44.0)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(5, 44.0), 5 * base, places=9)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 88.0), 2 * base, places=9)

    def test_ppm_pressure_and_temperature(self):
        base = units.ppm_to_mg_per_m3(1, 28.0, t_c=20.0, p_kpa=101.325)
        # ideal gas: double pressure doubles the mass concentration
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 28.0, t_c=20.0, p_kpa=202.65),
                               2 * base, places=9)
        # ideal gas: at fixed pressure, concentration scales with 1/T in kelvin
        t1, t2 = 0.0, 100.0
        c1 = units.ppm_to_mg_per_m3(1, 28.0, t_c=t1)
        c2 = units.ppm_to_mg_per_m3(1, 28.0, t_c=t2)
        self.assertAlmostEqual(c1 / c2, (t2 + 273.15) / (t1 + 273.15), places=9)

    def test_wind_cardinal_directions(self):
        # wind from north blows toward the south: v negative
        u, v = units.wind_components(10, 0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, -10.0, places=9)
        # wind from south blows northward
        u, v = units.wind_components(10, 180)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 10.0, places=9)
        # wind from east blows westward: u negative
        u, v = units.wind_components(10, 90)
        self.assertAlmostEqual(u, -10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)
        # wind from west blows eastward
        u, v = units.wind_components(10, 270)
        self.assertAlmostEqual(u, 10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_wind_from_northeast_blows_to_southwest(self):
        u, v = units.wind_components(10, 45)
        self.assertAlmostEqual(u, -10 / math.sqrt(2), places=9)
        self.assertAlmostEqual(v, -10 / math.sqrt(2), places=9)

    def test_wind_speed_is_preserved_and_zero_speed_is_still(self):
        for d in (0, 17, 133, 250, 359.5):
            u, v = units.wind_components(7.5, d)
            self.assertAlmostEqual(math.hypot(u, v), 7.5, places=9)
        self.assertEqual(units.wind_components(0, 123), (0.0, 0.0))

    def test_activity_after_half_lives(self):
        self.assertAlmostEqual(units.activity_after(100, 2, 0), 100.0, places=9)
        # 120 min = 2 h = one half-life
        self.assertAlmostEqual(units.activity_after(100, 2, 120), 50.0, places=9)
        # 240 min = two half-lives
        self.assertAlmostEqual(units.activity_after(100, 2, 240), 25.0, places=9)

    def test_activity_after_uses_minutes_and_hours_correctly(self):
        # half-life 1 h, 30 min elapsed: 100 * 0.5**0.5
        self.assertAlmostEqual(units.activity_after(100, 1.0, 30),
                               100 * math.sqrt(0.5), places=9)


class TestIntegrate(unittest.TestCase):

    def test_trapezoid_exact_for_linear_curve(self):
        # integral of y = x from 0 to 2 is 2
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0, places=9)

    def test_trapezoid_unequal_steps(self):
        # constant y = 1 over x from 0 to 3, uneven steps: area 3
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [1, 1, 1]), 3.0, places=9)
        # points (0,0),(0.5,0.5),(2,0) with steps 0.5 and 1.5:
        # 0.5 * (0 + 0.5) / 2 + 1.5 * (0.5 + 0) / 2 = 0.125 + 0.375 = 0.5
        self.assertAlmostEqual(integrate.trapezoid([0, 0.5, 2], [0, 0.5, 0]), 0.5,
                               places=9)

    def test_trapezoid_drops_missing_point_and_joins_neighbours(self):
        # points (0,0),(2,4),(3,4) after dropping x=1: area 4 + 4 = 8
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 3], [0, None, 4, 4]),
                               8.0, places=9)

    def test_trapezoid_missing_at_the_end_is_ignored(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [1, 1, None]), 1.0, places=9)

    def test_trapezoid_decreasing_x_gives_opposite_sign(self):
        self.assertAlmostEqual(integrate.trapezoid([3, 2, 1, 0], [1, 1, 1, 1]), -3.0,
                               places=9)
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0, places=9)
        self.assertAlmostEqual(integrate.trapezoid([2, 1, 0], [2, 1, 0]), -2.0, places=9)

    def test_mean_between_linear_curve_at_inner_points(self):
        # y = x, mean over [0.5, 2.5] is 1.5
        x = [0, 1, 2, 3]
        y = [0, 1, 2, 3]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0.5, 2.5), 1.5, places=9)

    def test_mean_between_at_data_points(self):
        # y = x, mean over [0, 2] is 1
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2, 3], [0, 1, 2, 3], 0, 2),
                               1.0, places=9)

    def test_mean_between_inside_one_segment(self):
        # y = x, mean over [0.5, 0.75] is 0.625
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 0.75),
                               0.625, places=9)

    def test_mean_between_with_missing_value_interpolates_across_gap(self):
        # y = x with the point at x=1 missing; interpolation between (0,0) and (2,2)
        # gives the same line, so the mean over [0, 2] is 1
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, None, 2], 0, 2),
                               1.0, places=9)

    def test_mean_between_outside_data_raises(self):
        x = [0, 1, 2, 3]
        y = [0, 1, 2, 3]
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, -1, 2)
        with self.assertRaises(ValueError):
            integrate.mean_between(x, y, 1, 4)


class TestTableStats(unittest.TestCase):

    def test_column_means_ignore_missing(self):
        table = [[1, None], [3, 4], [None, 6]]
        self.assertEqual(table_stats.column_means(table), [2.0, 5.0])

    def test_column_with_no_value_gives_none(self):
        self.assertEqual(table_stats.column_means([[None, 1], [None, 3]]), [None, 2.0])

    def test_sample_variance_is_unbiased(self):
        # [1,2,3,4]: mean 2.5, squared deviations sum 5, divided by n-1=3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5 / 3, places=9)

    def test_sample_variance_ignores_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 2, 3, 4]),
                               5 / 3, places=9)

    def test_standard_error_uses_count_without_missing(self):
        expected = math.sqrt((5 / 3) / 4)
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]), expected, places=9)
        self.assertAlmostEqual(table_stats.standard_error([1, None, 2, 3, 4]),
                               expected, places=9)

    def test_welch_t_known_values(self):
        # a = [1,2,3,4], b = [2,4,6,8]
        # va = (5/3)/4 = 5/12, vb = (20/3)/4 = 5/3, diff of means = -2.5
        # t = -2.5 / sqrt(25/12) = -sqrt(3); df = (25/12)^2 / ((5/12)^2/3 + (5/3)^2/3) = 75/17
        t, df = table_stats.welch_t([1, 2, 3, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(t, -math.sqrt(3), places=9)
        self.assertAlmostEqual(df, 75 / 17, places=9)

    def test_welch_t_ignores_missing(self):
        t, df = table_stats.welch_t([1, 2, 3, 4, None], [2, 4, 6, 8])
        self.assertAlmostEqual(t, -math.sqrt(3), places=9)
        self.assertAlmostEqual(df, 75 / 17, places=9)

    def test_welch_t_swapping_samples_flips_sign(self):
        t1, df1 = table_stats.welch_t([1, 2, 3, 4], [2, 4, 6, 8])
        t2, df2 = table_stats.welch_t([2, 4, 6, 8], [1, 2, 3, 4])
        self.assertAlmostEqual(t2, -t1, places=9)
        self.assertAlmostEqual(df2, df1, places=9)

    def test_pearson_perfect_correlation(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0, places=9)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0, places=9)

    def test_pearson_known_value(self):
        # x = 1..5, y = [2,1,4,3,5]: sxy = 8, sxx = syy = 10, r = 0.8
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]),
                               0.8, places=9)

    def test_pearson_row_counts_only_if_both_present(self):
        # the rows with a missing value must be dropped entirely
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, None], [2, 4, 6, 100]),
                               1.0, places=9)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [2, 4, 6, None]),
                               1.0, places=9)
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4, 5], [2, 1, None, 3, 5]),
                               table_stats.pearson([1, 2, 4, 5], [2, 1, 3, 5]), places=9)


class TestSeries(unittest.TestCase):

    def test_moving_average_centred_window_3(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 5], 3),
                         [None, 2.0, 3.0, 4.0, None])

    def test_moving_average_keeps_length_and_nones_where_window_does_not_fit(self):
        result = series.moving_average([1, 2, 3, 4, 5], 5)
        self.assertEqual(len(result), 5)
        self.assertEqual(result, [None, None, 3.0, None, None])

    def test_moving_average_window_one_is_identity(self):
        self.assertEqual(series.moving_average([4, 5, 6], 1), [4.0, 5.0, 6.0])

    def test_moving_average_even_or_nonpositive_window_raises(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], 2)
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], 0)
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3], -3)

    def test_circular_mean_wraps_around_north(self):
        r = series.circular_mean([350, 10])
        self.assertLess(min(abs(r), abs(r - 360)), 1e-9)

    def test_circular_mean_simple(self):
        self.assertAlmostEqual(series.circular_mean([10, 20]), 15.0, places=9)
        self.assertAlmostEqual(series.circular_mean([350, 340]), 345.0, places=9)
        self.assertAlmostEqual(series.circular_mean([90, 90]), 90.0, places=9)
        self.assertAlmostEqual(series.circular_mean([-10]), 350.0, places=9)

    def test_circular_mean_range_is_zero_to_360_exclusive(self):
        for angles in ([-1e-12], [-0.0], [359.9999999], [720.0, -10.0], [123.0]):
            r = series.circular_mean(angles)
            self.assertGreaterEqual(r, 0.0)
            self.assertLess(r, 360.0)

    def test_half_life_exact_exponential(self):
        # counts halve every 1 time unit
        self.assertAlmostEqual(series.half_life([0, 1, 2, 3], [8, 4, 2, 1]), 1.0, places=9)

    def test_half_life_has_unit_of_times(self):
        self.assertAlmostEqual(series.half_life([0, 2, 4, 6], [8, 4, 2, 1]), 2.0, places=9)
        self.assertAlmostEqual(series.half_life([0, 60, 120, 180], [8, 4, 2, 1]),
                               60.0, places=9)

    def test_half_life_independent_of_count_scale(self):
        self.assertAlmostEqual(series.half_life([0, 1, 2, 3], [16, 8, 4, 2]), 1.0, places=9)

    def test_autocorrelation_known_value(self):
        # mean 3, deviations -2,-1,0,1,2; top = 2+0+0+2 = 4; bottom = 10
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 1), 0.4, places=9)

    def test_autocorrelation_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 0), 1.0, places=9)

    def test_autocorrelation_negative_at_large_lag(self):
        # top = (-2)(2) = -4, bottom = 10
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 4), -0.4, places=9)

    def test_autocorrelation_alternating_series(self):
        # mean 0; top = -1-1-1 = -3; bottom = 4
        self.assertAlmostEqual(series.autocorrelation([1, -1, 1, -1], 1), -0.75, places=9)

    def test_autocorrelation_lag_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3, 4, 5], 5)
        with self.assertRaises(ValueError):
            series.autocorrelation([1, 2, 3, 4, 5], -1)


if __name__ == "__main__":
    unittest.main()
