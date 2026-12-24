"""Tests that check the four modules against the rules in DESCRIPTION.md.

Run from this folder with:  python3 -m unittest test_suite
"""
import math
import unittest

import integrate
import series
import table_stats
import units


class UnitsTests(unittest.TestCase):

    def test_celsius_to_kelvin(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15)
        self.assertAlmostEqual(units.celsius_to_kelvin(25.0), 298.15)
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0)

    def test_fahrenheit_change_is_a_difference_not_an_offset(self):
        # 18 F of change is 10 C of change; no 32 F offset applies.
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(18.0), 10.0)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0.0), 0.0)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-9.0), -5.0)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(32.0), 17.7777777778)

    def test_ppm_to_mg_per_m3_default_state(self):
        # 1 ppm of a gas with molar mass 28.97 g/mol at 25 C and 101.325 kPa.
        # Molar concentration = 1e-6 * p / (R T) mol/m3; mass = that * M g/m3;
        # times 1000 for mg/m3.
        r = 8.314462618
        expected = 1e-6 * 101325.0 / (r * 298.15) * 28.97 * 1000.0
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1.0, 28.97), expected, places=9)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1.0, 28.97), 1.184, places=2)

    def test_ppm_to_mg_per_m3_explicit_arguments_match_defaults(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(7.0, 44.01),
            units.ppm_to_mg_per_m3(7.0, 44.01, t_c=25.0, p_kpa=101.325))

    def test_ppm_to_mg_per_m3_stp_molar_volume(self):
        # At 0 C and 101.325 kPa one mole of ideal gas occupies about 22.414 L,
        # so 1 ppm of CO2 (44.01 g/mol) is about 44.01 / 0.022414 * 1e-6 g/m3.
        value = units.ppm_to_mg_per_m3(1.0, 44.01, t_c=0.0, p_kpa=101.325)
        self.assertAlmostEqual(value, 44.01 / 0.0224139 * 1e-6 * 1000.0, places=3)

    def test_ppm_to_mg_per_m3_scaling(self):
        base = units.ppm_to_mg_per_m3(2.0, 30.0)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(4.0, 30.0), 2 * base)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(2.0, 60.0), 2 * base)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(2.0, 30.0, p_kpa=2 * 101.325), 2 * base)

    def test_ppm_to_mg_per_m3_hotter_gas_is_less_dense(self):
        cold = units.ppm_to_mg_per_m3(1.0, 30.0, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(1.0, 30.0, t_c=100.0)
        self.assertAlmostEqual(hot / cold, 273.15 / 373.15)

    def test_wind_from_north_blows_south(self):
        u, v = units.wind_components(5.0, 0.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, -5.0)

    def test_wind_from_east_blows_west(self):
        u, v = units.wind_components(5.0, 90.0)
        self.assertAlmostEqual(u, -5.0)
        self.assertAlmostEqual(v, 0.0)

    def test_wind_from_south_blows_north(self):
        u, v = units.wind_components(5.0, 180.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, 5.0)

    def test_wind_from_west_blows_east(self):
        u, v = units.wind_components(5.0, 270.0)
        self.assertAlmostEqual(u, 5.0)
        self.assertAlmostEqual(v, 0.0)

    def test_wind_from_northeast(self):
        # From NE the wind blows toward SW: both components are negative.
        u, v = units.wind_components(2.0, 45.0)
        self.assertAlmostEqual(u, -2.0 / math.sqrt(2))
        self.assertAlmostEqual(v, -2.0 / math.sqrt(2))

    def test_wind_speed_is_preserved(self):
        for direction in (0.0, 37.0, 123.4, 250.0, 359.0):
            u, v = units.wind_components(3.5, direction)
            self.assertAlmostEqual(math.hypot(u, v), 3.5)

    def test_activity_no_time(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0)

    def test_activity_one_half_life(self):
        # half-life is in hours, elapsed time in minutes: 2 h = 120 min
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0)

    def test_activity_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0)

    def test_activity_fraction_of_half_life(self):
        # 30 min is a quarter of a 2 h half-life: factor 0.5 ** 0.25
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 30.0), 1000.0 * 0.5 ** 0.25)
        # 60 min with a 1 h half-life is exactly one half-life
        self.assertAlmostEqual(units.activity_after(8.0, 1.0, 60.0), 4.0)


class IntegrateTests(unittest.TestCase):

    def test_trapezoid_constant(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 3, 4], [3, 3, 3, 3, 3]), 12.0)

    def test_trapezoid_linear_uniform_steps(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1], [0, 1]), 0.5)
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_trapezoid_uneven_steps(self):
        # integral of y = x from 0 to 2 is 2, whatever the spacing of x
        self.assertAlmostEqual(integrate.trapezoid([0.0, 0.5, 2.0], [0.0, 0.5, 2.0]), 2.0)
        self.assertAlmostEqual(integrate.trapezoid([0.0, 0.1, 1.5, 2.0], [0.0, 0.1, 1.5, 2.0]), 2.0)

    def test_trapezoid_missing_point_is_dropped_and_neighbours_joined(self):
        # Points (0,0), (2,2), (3,3) remain: area 2 + 2.5 = 4.5.
        # Treating the missing value as zero would give a different answer.
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [0, None, 2, 3]), 4.5)

    def test_trapezoid_missing_at_ends(self):
        self.assertAlmostEqual(
            integrate.trapezoid([0, 1, 2, 3], [None, 1, 1, None]), 1.0)

    def test_trapezoid_decreasing_x_gives_opposite_sign(self):
        # integral from 2 down to 0 of x dx is -2
        self.assertAlmostEqual(integrate.trapezoid([2, 1, 0], [2, 1, 0]), -2.0)
        # the same curve traversed in increasing x gives the positive area
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0)

    def test_mean_between_whole_range(self):
        # mean of y = x over [0, 2] is 1
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0, 2), 1.0)

    def test_mean_between_inside_points(self):
        # mean of y = x over [0.5, 1.5] is 1
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 1.5), 1.0)

    def test_mean_between_interpolates_start_and_end(self):
        # y = 2x on [0, 2]; mean over [0.5, 1.5] is 2
        self.assertAlmostEqual(integrate.mean_between([0, 2], [0, 4], 0.5, 1.5), 2.0)

    def test_mean_between_uneven_steps(self):
        # y = x^2 over [0, 2]: mean = (8/3)/2 = 4/3. Use a fine grid so the
        # piecewise linear curve is close; the tolerance covers the error.
        xs = [i * 0.01 for i in range(201)]
        ys = [x * x for x in xs]
        self.assertAlmostEqual(integrate.mean_between(xs, ys, 0.0, 2.0), 4.0 / 3.0, places=3)

    def test_mean_between_skips_missing_values(self):
        # y = 2x with the middle point missing: still a straight line
        self.assertAlmostEqual(
            integrate.mean_between([0, 1, 2], [0, None, 4], 0.5, 1.5), 2.0)

    def test_mean_between_constant_curve(self):
        self.assertAlmostEqual(
            integrate.mean_between([0, 0.7, 3.0], [5, 5, 5], 0.2, 2.9), 5.0)

    def test_mean_between_start_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], -0.1, 1.0)

    def test_mean_between_end_outside_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 0.5, 2.1)

    def test_mean_between_edges_of_data_are_allowed(self):
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 2], 0.0, 2.0), 1.0)


class TableStatsTests(unittest.TestCase):

    def test_column_means(self):
        table = [[1, 10], [3, 20], [5, 30]]
        self.assertEqual(table_stats.column_means(table), [3.0, 20.0])

    def test_column_means_ignore_missing(self):
        table = [[1, None], [3, 4], [None, 6]]
        self.assertEqual(table_stats.column_means(table), [2.0, 5.0])

    def test_column_mean_of_no_values_is_none(self):
        table = [[None, 1], [None, 3]]
        self.assertEqual(table_stats.column_means(table), [None, 2.0])

    def test_sample_variance_unbiased(self):
        # mean 2.5, squared deviations sum 5, divided by n - 1 = 3
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5.0 / 3.0)

    def test_sample_variance_two_values(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, 3]), 2.0)

    def test_sample_variance_ignores_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 2, 3, 4]), 5.0 / 3.0)

    def test_standard_error(self):
        # sqrt(variance / n) with n = 4
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]),
                               math.sqrt(5.0 / 3.0 / 4.0))

    def test_standard_error_counts_only_present_values(self):
        self.assertAlmostEqual(table_stats.standard_error([1, None, 2, 3, 4]),
                               math.sqrt(5.0 / 3.0 / 4.0))

    def test_welch_t_and_df(self):
        # a = [1, 2, 3]: mean 2, variance 1. b = [2, 4, 6, 8]: mean 5, variance 20/3.
        # t = (2 - 5) / sqrt(1/3 + 5/3) = -3 / sqrt(2)
        # df = (2)^2 / ((1/3)^2 / 2 + (5/3)^2 / 3) = 216 / 53
        t, df = table_stats.welch_t([1, 2, 3], [2, 4, 6, 8])
        self.assertAlmostEqual(t, -3.0 / math.sqrt(2.0))
        self.assertAlmostEqual(df, 216.0 / 53.0)

    def test_welch_t_swapping_samples_flips_sign(self):
        t1, df1 = table_stats.welch_t([1, 2, 3], [2, 4, 6, 8])
        t2, df2 = table_stats.welch_t([2, 4, 6, 8], [1, 2, 3])
        self.assertAlmostEqual(t1, -t2)
        self.assertAlmostEqual(df1, df2)

    def test_welch_t_ignores_missing(self):
        t, df = table_stats.welch_t([1, None, 2, 3], [2, 4, None, 6, 8])
        self.assertAlmostEqual(t, -3.0 / math.sqrt(2.0))
        self.assertAlmostEqual(df, 216.0 / 53.0)

    def test_welch_t_equal_means_gives_zero(self):
        t, _ = table_stats.welch_t([1, 2, 3], [1, 2, 3])
        self.assertAlmostEqual(t, 0.0)

    def test_pearson_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)

    def test_pearson_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)

    def test_pearson_known_value(self):
        # Sxy = 4, Sxx = Syy = 5, r = 0.8
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3, 4], [1, 3, 2, 4]), 0.8)

    def test_pearson_row_with_missing_x_is_dropped(self):
        x = [1, 2, None, 3, 4]
        y = [1, 3, 9, 2, 4]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)

    def test_pearson_row_with_missing_y_is_dropped(self):
        x = [1, 2, 3, 4, 9]
        y = [1, 3, 2, 4, None]
        self.assertAlmostEqual(table_stats.pearson(x, y), 0.8)


class SeriesTests(unittest.TestCase):

    def test_moving_average_window_three(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 5], 3),
                         [None, 2.0, 3.0, 4.0, None])

    def test_moving_average_keeps_length(self):
        values = [1, 2, 3, 4, 5, 6, 7]
        self.assertEqual(len(series.moving_average(values, 5)), len(values))

    def test_moving_average_window_five(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 5], 5),
                         [None, None, 3.0, None, None])

    def test_moving_average_window_one_is_identity(self):
        self.assertEqual(series.moving_average([4, 8, 1], 1), [4.0, 8.0, 1.0])

    def test_moving_average_window_too_large_gives_all_none(self):
        self.assertEqual(series.moving_average([1, 2, 3], 5), [None, None, None])

    def test_moving_average_even_window_raises(self):
        with self.assertRaises(ValueError):
            series.moving_average([1, 2, 3, 4], 2)

    @staticmethod
    def _circular_distance(a, b):
        d = abs(a - b) % 360.0
        return min(d, 360.0 - d)

    def test_circular_mean_wraps_around_north(self):
        result = series.circular_mean([355.0, 5.0])
        self.assertLess(self._circular_distance(result, 0.0), 1e-9)

    def test_circular_mean_simple(self):
        self.assertAlmostEqual(series.circular_mean([90.0, 90.0]), 90.0)
        self.assertAlmostEqual(series.circular_mean([0.0, 90.0]), 45.0)

    def test_circular_mean_three_angles(self):
        # sin and cos sums give atan(0.34202 / 2.90931), about 6.704 degrees
        self.assertAlmostEqual(series.circular_mean([350.0, 10.0, 20.0]), 6.704, delta=0.01)

    def test_circular_mean_negative_angle_is_mapped_into_range(self):
        result = series.circular_mean([-10.0])
        self.assertAlmostEqual(result, 350.0)

    def test_circular_mean_range(self):
        for angles in ([10.0], [200.0, 300.0], [359.0], [-1.0, 1.0, 180.0]):
            result = series.circular_mean(angles)
            self.assertGreaterEqual(result, 0.0)
            self.assertLess(result, 360.0)

    def test_half_life_exact_exponential(self):
        # counts = 1000 * 0.5 ** (t / 3): half-life 3
        times = [0.0, 2.0, 4.0, 6.0]
        counts = [1000.0 * 0.5 ** (t / 3.0) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 3.0)

    def test_half_life_unit_follows_times(self):
        times = [0.0, 1.0, 2.0, 3.0]
        counts = [0.5 ** t for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 1.0)
        minutes = [60.0 * t for t in times]
        self.assertAlmostEqual(series.half_life(minutes, counts), 60.0)

    def test_half_life_ignores_scale_of_counts(self):
        times = [0.0, 2.0, 4.0]
        counts = [50.0 * 0.5 ** (t / 4.0) for t in times]
        self.assertAlmostEqual(series.half_life(times, counts), 4.0)

    def test_autocorrelation_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 0), 1.0)

    def test_autocorrelation_lag_one(self):
        # deviations -2, -1, 0, 1, 2; top = 4, bottom = 10
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 1), 0.4)

    def test_autocorrelation_lag_two(self):
        # top = -1, bottom = 10
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 2), -0.1)

    def test_autocorrelation_alternating(self):
        # mean 0, products 1*-1, -1*1, 1*-1 sum to -3; bottom 4
        self.assertAlmostEqual(series.autocorrelation([1, -1, 1, -1], 1), -0.75)


if __name__ == "__main__":
    unittest.main()
