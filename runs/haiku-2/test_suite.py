"""Tests for units, integrate, table_stats and series, written from DESCRIPTION.md.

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
        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15, places=9)
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)
        self.assertAlmostEqual(units.celsius_to_kelvin(100), 373.15, places=9)

    def test_fahrenheit_change_is_a_difference_not_an_absolute_value(self):
        # A difference of 9 F is a difference of 5 C.
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9), 5.0, places=9)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18), -10.0, places=9)
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0), 0.0, places=9)
        # 32 F is not the freezing point here: as a difference it is 17.78 C.
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(32), 160.0 / 9.0, places=9)

    def test_ppm_to_mg_per_m3_known_value_co_at_25c(self):
        # 1 ppm of CO (28 g/mol) at 25 C and 101.325 kPa is about 1.145 mg/m3.
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 28.0), 1.1445, places=3)

    def test_ppm_to_mg_per_m3_known_value_co_at_0c(self):
        # At 0 C the same gas is about 1.249 mg/m3.
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 28.0, t_c=0.0), 1.2495, places=3)

    def test_ppm_to_mg_per_m3_is_proportional_to_ppm_and_molar_mass(self):
        base = units.ppm_to_mg_per_m3(1, 44.0)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(10, 44.0), 10 * base, places=9)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 88.0), 2 * base, places=9)

    def test_ppm_to_mg_per_m3_pressure_and_temperature(self):
        base = units.ppm_to_mg_per_m3(1, 28.0)
        # Concentration rises with pressure and falls with temperature.
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 28.0, p_kpa=2 * 101.325), 2 * base, places=9)
        t_k_ratio = (25.0 + 273.15) / (100.0 + 273.15)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1, 28.0, t_c=100.0), base * t_k_ratio, places=9)

    def test_wind_components_from_north_blows_south(self):
        u, v = units.wind_components(10.0, 0.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, -10.0, places=9)

    def test_wind_components_from_east_blows_west(self):
        u, v = units.wind_components(10.0, 90.0)
        self.assertAlmostEqual(u, -10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_wind_components_from_south_blows_north(self):
        u, v = units.wind_components(10.0, 180.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 10.0, places=9)

    def test_wind_components_from_west_blows_east(self):
        u, v = units.wind_components(10.0, 270.0)
        self.assertAlmostEqual(u, 10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_wind_components_from_northeast(self):
        # Wind from the north-east blows toward the south-west: both components negative.
        u, v = units.wind_components(2.0, 45.0)
        self.assertAlmostEqual(u, -math.sqrt(2), places=9)
        self.assertAlmostEqual(v, -math.sqrt(2), places=9)

    def test_activity_after_no_time(self):
        self.assertAlmostEqual(units.activity_after(500.0, 2.0, 0.0), 500.0, places=9)

    def test_activity_after_one_half_life(self):
        # Half-life 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(500.0, 2.0, 120.0), 250.0, places=9)

    def test_activity_after_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(500.0, 2.0, 240.0), 125.0, places=9)

    def test_activity_after_fractional_half_life(self):
        # Half-life 1 h, elapsed 30 min: a factor 1/sqrt(2).
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 30.0), 100.0 / math.sqrt(2), places=9)


class IntegrateTests(unittest.TestCase):

    def test_trapezoid_linear_function(self):
        # Integral of y = x over [0, 2] is 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [0, 1, 2]), 2.0, places=9)

    def test_trapezoid_triangle(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 2], [0, 4]), 4.0, places=9)

    def test_trapezoid_unequal_steps(self):
        # Constant 1 over [0, 3] with steps 1 and 2.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 3], [1, 1, 1]), 3.0, places=9)

    def test_trapezoid_decreasing_x_gives_opposite_sign(self):
        self.assertAlmostEqual(integrate.trapezoid([2, 1, 0], [1, 1, 1]), -2.0, places=9)

    def test_trapezoid_drops_missing_point_and_joins_neighbours(self):
        # The point at x=1 is dropped; the line runs from (0, 0) to (2, 4).
        # Area on [0, 2] is 4, area on [2, 3] is (4 + 6) / 2 = 5.
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2, 3], [0, None, 4, 6]), 9.0, places=9)

    def test_trapezoid_missing_at_end(self):
        self.assertAlmostEqual(integrate.trapezoid([0, 1, 2], [1, 2, None]), 1.5, places=9)

    def test_trapezoid_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            integrate.trapezoid([0, 1, 2], [0, 1])

    def test_mean_between_linear_curve(self):
        # y = x: the mean over [0, 4] and over [1, 3] is the midpoint.
        x = [0, 1, 2, 3, 4]
        y = [0, 1, 2, 3, 4]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 4), 2.0, places=9)
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 2.0, places=9)

    def test_mean_between_constant_curve(self):
        self.assertAlmostEqual(integrate.mean_between([0, 10], [5, 5], 2.5, 7.5), 5.0, places=9)

    def test_mean_between_piecewise_linear_over_data_points(self):
        # Piecewise linear through (0,0), (1,1), (2,4): area 0.5 + 2.5 = 3, mean 1.5.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 4], 0, 2), 1.5, places=9)

    def test_mean_between_interpolates_at_non_data_start_and_end(self):
        # Curve through (0,0), (1,1), (2,4). Between 0.5 and 1.5 the values are 0.5, 1, 2.5.
        # Area = 0.375 + 0.875 = 1.25 over a length of 1.
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2], [0, 1, 4], 0.5, 1.5), 1.25, places=9)

    def test_mean_between_skips_missing_point(self):
        # Missing point at x=1 is joined by a line from (0, 0) to (2, 4); total area 9 over [0, 3].
        self.assertAlmostEqual(integrate.mean_between([0, 1, 2, 3], [0, None, 4, 6], 0, 3), 3.0, places=9)

    def test_mean_between_start_before_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], -0.1, 1.0)

    def test_mean_between_end_after_data_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1.0, 2.1)

    def test_mean_between_start_not_less_than_end_raises(self):
        with self.assertRaises(ValueError):
            integrate.mean_between([0, 1, 2], [0, 1, 2], 1.0, 1.0)


class TableStatsTests(unittest.TestCase):

    def test_column_means_ignores_missing(self):
        table = [[1, None], [3, 4], [None, 6]]
        self.assertEqual(table_stats.column_means(table), [2.0, 5.0])

    def test_column_means_all_missing_column_gives_none(self):
        table = [[1, None], [3, None]]
        self.assertEqual(table_stats.column_means(table), [2.0, None])

    def test_sample_variance(self):
        # Mean 2.5, squared deviations sum to 5, divided by n - 1 = 3.
        self.assertAlmostEqual(table_stats.sample_variance([1, 2, 3, 4]), 5.0 / 3.0, places=9)

    def test_sample_variance_ignores_missing(self):
        self.assertAlmostEqual(table_stats.sample_variance([1, None, 2, 3, 4]), 5.0 / 3.0, places=9)

    def test_sample_variance_of_constant_is_zero(self):
        self.assertAlmostEqual(table_stats.sample_variance([7, 7, 7]), 0.0, places=9)

    def test_sample_variance_needs_two_values(self):
        with self.assertRaises(ValueError):
            table_stats.sample_variance([5])
        with self.assertRaises(ValueError):
            table_stats.sample_variance([None, 5])

    def test_standard_error(self):
        # sqrt((5/3) / 4)
        self.assertAlmostEqual(table_stats.standard_error([1, 2, 3, 4]),
                               math.sqrt((5.0 / 3.0) / 4.0), places=9)

    def test_standard_error_counts_only_present_values(self):
        self.assertAlmostEqual(table_stats.standard_error([1, None, 2, 3, 4]),
                               math.sqrt((5.0 / 3.0) / 4.0), places=9)

    def test_welch_equal_sizes_known_values(self):
        # a = [1, 2, 3], b = [4, 5, 6]: both variances are 1/3, so df = 4 exactly.
        t, df = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(t, -3.0 * math.sqrt(1.5), places=9)
        self.assertAlmostEqual(df, 4.0, places=9)

    def test_welch_unequal_sizes_known_values(self):
        # a = [1..5], b = [2, 4, ..., 12]: t = -4 / sqrt(17/6), df about 6.9718.
        t, df = table_stats.welch_t([1, 2, 3, 4, 5], [2, 4, 6, 8, 10, 12])
        self.assertAlmostEqual(t, -4.0 / math.sqrt(17.0 / 6.0), places=9)
        self.assertAlmostEqual(df, 6.9718, places=3)

    def test_welch_swapping_samples_negates_t_keeps_df(self):
        a = [1.0, 2.5, 3.0, 7.0]
        b = [2.0, 4.0, 6.0, 8.0, 10.0]
        t1, df1 = table_stats.welch_t(a, b)
        t2, df2 = table_stats.welch_t(b, a)
        self.assertAlmostEqual(t1, -t2, places=9)
        self.assertAlmostEqual(df1, df2, places=9)

    def test_welch_ignores_missing(self):
        t1, df1 = table_stats.welch_t([1, 2, None, 3], [4, 5, 6])
        t2, df2 = table_stats.welch_t([1, 2, 3], [4, 5, 6])
        self.assertAlmostEqual(t1, t2, places=9)
        self.assertAlmostEqual(df1, df2, places=9)

    def test_pearson_perfect_positive(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [2, 4, 6]), 1.0, places=9)

    def test_pearson_perfect_negative(self):
        self.assertAlmostEqual(table_stats.pearson([1, 2, 3], [6, 4, 2]), -1.0, places=9)

    def test_pearson_row_dropped_when_either_value_missing(self):
        # Rows 2 and 3 each have a missing value and must not count.
        # Kept pairs: (1, 2), (4, 8), (5, 10), and y = 2x holds for all of them, so r = 1.
        x = [1, None, 3, 4, 5]
        y = [2, 100, None, 8, 10]
        self.assertAlmostEqual(table_stats.pearson(x, y), 1.0, places=9)

    def test_pearson_known_value_with_missing(self):
        # Kept pairs: (1, 2), (3, 5), (4, 8). Means: x = 8/3, y = 5.
        # dx = -5/3, 1/3, 4/3; dy = -3, 0, 3; sxy = 5 + 0 + 4 = 9;
        # sxx = 42/9; syy = 18; r = 9 / sqrt(42/9 * 18) = 9 / sqrt(84).
        x = [1, 2, 3, 4]
        y = [2, None, 5, 8]
        self.assertAlmostEqual(table_stats.pearson(x, y), 9.0 / math.sqrt(84.0), places=9)

    def test_pearson_length_mismatch_raises(self):
        with self.assertRaises(ValueError):
            table_stats.pearson([1, 2, 3], [1, 2])


class SeriesTests(unittest.TestCase):

    def test_moving_average_window_3(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 5], 3),
                         [None, 2.0, 3.0, 4.0, None])

    def test_moving_average_window_1_is_identity(self):
        self.assertEqual(series.moving_average([1, 2, 3], 1), [1.0, 2.0, 3.0])

    def test_moving_average_window_longer_than_series_is_all_none(self):
        self.assertEqual(series.moving_average([1, 2, 3], 5), [None, None, None])

    def test_moving_average_full_window_gives_single_mean(self):
        self.assertEqual(series.moving_average([1, 2, 3, 4, 5], 5),
                         [None, None, 3.0, None, None])

    def test_circular_mean_simple(self):
        self.assertAlmostEqual(series.circular_mean([0.0, 90.0]), 45.0, places=9)
        self.assertAlmostEqual(series.circular_mean([10.0, 20.0, 30.0]), 20.0, places=9)

    def test_circular_mean_wraps_around_north(self):
        # 350 and 10 degrees: the mean is north. Accept 0 or a value just below 360.
        m = series.circular_mean([350.0, 10.0])
        distance = min(m, 360.0 - m)
        self.assertLess(distance, 1e-9)

    def test_circular_mean_negative_angle_is_mapped_into_range(self):
        self.assertAlmostEqual(series.circular_mean([-10.0]), 350.0, places=9)

    def test_circular_mean_result_range(self):
        for angles in ([0.0], [359.9], [-0.0001], [180.0, 181.0], [1.0, 359.0, 0.5]):
            m = series.circular_mean(angles)
            self.assertGreaterEqual(m, 0.0)
            self.assertLess(m, 360.0)

    def test_half_life_exact_halving(self):
        # Counts halve every 1 unit of time.
        self.assertAlmostEqual(series.half_life([0, 1, 2, 3], [8, 4, 2, 1]), 1.0, places=9)

    def test_half_life_keeps_unit_of_times(self):
        # Counts halve every 2 minutes, so the half-life is 2 minutes.
        self.assertAlmostEqual(series.half_life([0, 2, 4, 6], [100, 50, 25, 12.5]), 2.0, places=9)

    def test_half_life_fit_on_noisy_data_is_least_squares(self):
        # ln(counts) lies exactly on a line for the first three points and is off for the last.
        # The least-squares slope for these logs is checked against a direct computation.
        times = [0.0, 1.0, 2.0, 3.0]
        counts = [16.0, 8.0, 4.0, 4.0]
        logs = [math.log(c) for c in counts]
        n = len(times)
        mt = sum(times) / n
        ml = sum(logs) / n
        slope = (sum((t - mt) * (l - ml) for t, l in zip(times, logs))
                 / sum((t - mt) ** 2 for t in times))
        self.assertAlmostEqual(series.half_life(times, counts), -math.log(2.0) / slope, places=9)

    def test_autocorrelation_lag_zero_is_one(self):
        self.assertAlmostEqual(series.autocorrelation([1, 2, 3, 4, 5], 0), 1.0, places=9)

    def test_autocorrelation_known_values(self):
        # Values 1..5: mean 3, squared deviations sum to 10.
        values = [1, 2, 3, 4, 5]
        self.assertAlmostEqual(series.autocorrelation(values, 1), 0.4, places=9)
        self.assertAlmostEqual(series.autocorrelation(values, 2), -0.1, places=9)
        self.assertAlmostEqual(series.autocorrelation(values, 4), -0.4, places=9)


if __name__ == "__main__":
    unittest.main()
