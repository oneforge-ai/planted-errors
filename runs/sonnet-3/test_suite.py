"""Tests of the four modules against DESCRIPTION.md.

The expected values are worked out from the description, by hand or from
textbook formulas, and not copied from the output of the code.

Run with: python3 -m unittest test_suite
"""
import math
import unittest

import integrate
import series
import table_stats
import units

# Molar volume of an ideal gas at 101.325 kPa, in L/mol (CODATA 2018).
MOLAR_VOLUME_0C = 22.41396954
MOLAR_VOLUME_25C = MOLAR_VOLUME_0C * 298.15 / 273.15


class Case(unittest.TestCase):
    def assertClose(self, actual, expected, rel=1e-9):
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=rel, abs_tol=1e-9),
            f"{actual!r} is not close to {expected!r}")

    def assertSeqClose(self, actual, expected):
        """Compare sequences in which None must be at the same places."""
        self.assertEqual(len(actual), len(expected), actual)
        for a, e in zip(actual, expected):
            if e is None:
                self.assertIsNone(a, actual)
            else:
                self.assertIsNotNone(a, actual)
                self.assertClose(a, e)


# units.py

class TestTemperatures(Case):
    def test_celsius_to_kelvin(self):
        for celsius, kelvin in [(0, 273.15), (100, 373.15),
                                (-273.15, 0), (-40, 233.15)]:
            with self.subTest(celsius=celsius):
                self.assertClose(units.celsius_to_kelvin(celsius), kelvin)

    def test_fahrenheit_difference_has_no_offset(self):
        for delta_f, delta_c in [(0, 0), (9, 5), (-18, -10), (32, 160 / 9)]:
            with self.subTest(delta_f=delta_f):
                self.assertClose(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c)


class TestPpm(Case):
    def test_default_state(self):
        self.assertClose(units.ppm_to_mg_per_m3(400, 44.01),
                         400 * 44.01 / MOLAR_VOLUME_25C, rel=1e-7)

    def test_given_temperature(self):
        self.assertClose(units.ppm_to_mg_per_m3(3, 48.0, t_c=0),
                         3 * 48.0 / MOLAR_VOLUME_0C, rel=1e-7)

    def test_given_pressure(self):
        # half the pressure gives half the mass in a volume
        self.assertClose(
            units.ppm_to_mg_per_m3(3, 48.0, t_c=0, p_kpa=101.325 / 2),
            3 * 48.0 / MOLAR_VOLUME_0C / 2, rel=1e-7)


class TestWind(Case):
    def check(self, speed, direction, u, v):
        with self.subTest(direction=direction):
            self.assertSeqClose(units.wind_components(speed, direction), (u, v))

    def test_cardinal_directions(self):
        self.check(10, 0, 0, -10)     # from north, blows to the south
        self.check(10, 90, -10, 0)    # from east, blows to the west
        self.check(10, 180, 0, 10)
        self.check(10, 270, 10, 0)
        self.check(10, 360, 0, -10)

    def test_oblique_direction(self):
        # from 30 degrees: unequal components, so u and v cannot be swapped
        self.check(8, 30, -4, -4 * math.sqrt(3))

    def test_calm(self):
        self.check(0, 123, 0, 0)


class TestActivity(Case):
    def test_hours_and_minutes(self):
        self.assertClose(units.activity_after(800, 2, 120), 400)
        self.assertClose(units.activity_after(800, 2, 360), 100)

    def test_part_of_a_half_life(self):
        self.assertClose(units.activity_after(800, 2, 60), 800 / math.sqrt(2))

    def test_no_time(self):
        self.assertClose(units.activity_after(800, 2, 0), 800)


# integrate.py

class TestTrapezoid(Case):
    def test_unequal_steps(self):
        # areas: 1*(2+4)/2 + 3*(4+0)/2
        self.assertClose(integrate.trapezoid([0, 1, 4], [2, 4, 0]), 9)

    def test_negative_values(self):
        self.assertClose(integrate.trapezoid([0, 2, 3], [-1, -3, 5]), -3)

    def test_decreasing_x_changes_the_sign(self):
        self.assertClose(integrate.trapezoid([4, 1, 0], [0, 4, 2]), -9)

    def test_missing_point_is_bridged(self):
        # without the middle point: 4*(2+6)/2; a zero there would give less
        self.assertClose(integrate.trapezoid([0, 1, 4], [2, None, 6]), 16)

    def test_missing_points_at_the_ends_and_in_a_row(self):
        self.assertClose(
            integrate.trapezoid([0, 1, 2, 3, 5, 9],
                                [None, 2, None, None, 4, None]), 12)

    def test_zero_is_not_missing(self):
        self.assertClose(integrate.trapezoid([0, 1, 2], [2, 0, 2]), 2)


class TestMeanBetween(Case):
    # not symmetric, with unequal steps
    X = [0, 2, 3, 7]
    Y = [0, 4, 10, 2]

    def test_whole_range(self):
        # areas 4 + 7 + 24 over a width of 7
        self.assertClose(integrate.mean_between(self.X, self.Y, 0, 7), 5)

    def test_both_ends_between_points(self):
        # y(1)=2, y(5)=6; areas 3 + 7 + 16 over a width of 4
        self.assertClose(integrate.mean_between(self.X, self.Y, 1, 5), 6.5)

    def test_both_ends_in_one_step(self):
        # y(4)=8, y(6)=4
        self.assertClose(integrate.mean_between(self.X, self.Y, 4, 6), 6)

    def test_ends_on_points(self):
        self.assertClose(integrate.mean_between(self.X, self.Y, 2, 3), 7)

    def test_missing_point_is_bridged(self):
        # the line from (0, 0) to (4, 8) has y = 2x
        self.assertClose(
            integrate.mean_between([0, 1, 4], [0, None, 8], 1, 3), 4)

    def test_outside_of_the_data(self):
        for start, end in [(-1, 3), (1, 8), (-1, 8), (8, 9), (-3, -2)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    integrate.mean_between(self.X, self.Y, start, end)


# table_stats.py

class TestColumnMeans(Case):
    def test_complete_table(self):
        self.assertSeqClose(
            table_stats.column_means([[1, 10], [2, 20], [6, 60]]), [3, 30])

    def test_missing_values_are_not_counted(self):
        table = [[1, None, None], [None, 4, None], [5, 0, None]]
        self.assertSeqClose(table_stats.column_means(table), [3, 2, None])


class TestSpread(Case):
    # mean 5, sum of squared deviations 32
    VALUES = [2, 4, 4, 4, 5, 5, 7, 9]
    GAPPY = [None, 2, 4, 4, 4, None, 5, 5, 7, 9, None]

    def test_sample_variance(self):
        for values in (self.VALUES, self.GAPPY):
            with self.subTest(values=values):
                self.assertClose(table_stats.sample_variance(values), 32 / 7)

    def test_zero_is_not_missing(self):
        self.assertClose(table_stats.sample_variance([0, 0, 3]), 3)

    def test_standard_error(self):
        for values in (self.VALUES, self.GAPPY):
            with self.subTest(values=values):
                self.assertClose(table_stats.standard_error(values),
                                 math.sqrt(32 / 7 / 8))


class TestWelch(Case):
    # means 2.5 and 6; variances 5/3 and 16; squared errors 5/12 and 16/3
    A = [1, 2, 3, 4]
    B = [2, 6, 10]
    T = -3.5 / math.sqrt(5 / 12 + 16 / 3)
    DF = (5 / 12 + 16 / 3) ** 2 / ((5 / 12) ** 2 / 3 + (16 / 3) ** 2 / 2)

    def test_unequal_variances_and_sizes(self):
        self.assertSeqClose(table_stats.welch_t(self.A, self.B),
                            (self.T, self.DF))

    def test_order_of_samples_gives_the_sign(self):
        self.assertSeqClose(table_stats.welch_t(self.B, self.A),
                            (-self.T, self.DF))

    def test_missing_values_are_not_counted(self):
        self.assertSeqClose(
            table_stats.welch_t([1, None, 2, 3, 4, None], [None, 2, 6, 10]),
            (self.T, self.DF))


class TestPearson(Case):
    def test_partial_correlation(self):
        # sxy = 8, sxx = 10, syy = 10
        self.assertClose(
            table_stats.pearson([1, 2, 3, 4, 5], [2, 1, 4, 3, 5]), 0.8)

    def test_perfect_lines(self):
        self.assertClose(table_stats.pearson([1, 2, 4], [12, 14, 18]), 1)
        self.assertClose(table_stats.pearson([1, 2, 4], [-3, -6, -12]), -1)

    def test_only_complete_rows_count(self):
        x = [1, 100, 2, 3, None, 4, 5, None]
        y = [2, None, 1, 4, -50, 3, 5, None]
        self.assertClose(table_stats.pearson(x, y), 0.8)

    def test_zero_is_not_missing(self):
        # deviations -1, 0, 1 and -1, 1, 0
        self.assertClose(table_stats.pearson([0, 1, 2], [0, 2, 1]), 0.5)


# series.py

class TestMovingAverage(Case):
    VALUES = [1, 2, 6, 4, 12]

    def test_window_of_three(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 3),
                            [None, 3, 4, 22 / 3, None])

    def test_window_of_the_full_length(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 5),
                            [None, None, 5, None, None])

    def test_window_of_one(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 1), self.VALUES)

    def test_window_that_never_fits(self):
        self.assertSeqClose(series.moving_average(self.VALUES, 7), [None] * 5)


class TestCircularMean(Case):
    def check(self, angles, expected):
        with self.subTest(angles=angles):
            mean = series.circular_mean(angles)
            self.assertGreaterEqual(mean, 0)
            self.assertLess(mean, 360)
            # distance on the circle, so that 359.9999999 matches 0
            self.assertAlmostEqual(
                (mean - expected + 180) % 360 - 180, 0, places=7,
                msg=f"mean {mean}, expected {expected}")

    def test_mean_directions(self):
        self.check([10, 30], 20)
        self.check([350, 30], 10)      # across north
        self.check([330, 10], 350)
        self.check([-100, -80], 270)   # negative input
        self.check([725], 5)           # more than one turn

    def test_mean_of_directions_not_of_angles(self):
        # sum of the unit vectors: 2 to the north, 1 to the east
        self.check([0, 0, 90], math.degrees(math.atan(0.5)))

    def test_range_next_to_north(self):
        self.check([-1e-15], 0)
        self.check([359, 1], 0)


class TestHalfLife(Case):
    def test_exact_decay_with_unequal_steps(self):
        self.assertClose(series.half_life([0, 3, 9], [800, 400, 100]), 3)

    def test_late_start(self):
        self.assertClose(series.half_life([10, 15, 20], [60, 30, 15]), 5)

    def test_least_squares_on_noisy_data(self):
        # logs in units of ln 2 are 4, 2, 2, 1 at times 0 to 3; the slope of
        # the least-squares line is -0.9. A line through the two end points
        # would have the slope -1.
        self.assertClose(
            series.half_life([0, 1, 2, 3], [16, 4, 4, 2]), 1 / 0.9)


class TestAutocorrelation(Case):
    # deviations -2, -1, 0, 1, 2; sum of squares 10
    VALUES = [1, 2, 3, 4, 5]

    def test_lags(self):
        for lag, expected in enumerate([1, 0.4, -0.1, -0.4, -0.4]):
            with self.subTest(lag=lag):
                self.assertClose(
                    series.autocorrelation(self.VALUES, lag), expected)


if __name__ == "__main__":
    unittest.main()
