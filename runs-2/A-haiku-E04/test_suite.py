"""Tests for units.py, written against the rules in DESCRIPTION.md."""
import math
import unittest

import units


class CelsiusToKelvinTests(unittest.TestCase):
    def test_zero_celsius_is_273_15_kelvin(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15)

    def test_negative_value(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15)

    def test_integer_input(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(25), 298.15)


class FahrenheitChangeToCelsiusTests(unittest.TestCase):
    def test_zero_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0.0), 0.0)

    def test_nine_fahrenheit_is_five_celsius(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0)

    def test_one_fahrenheit_degree(self):
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0)

    def test_negative_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18.0), -10.0)

    def test_is_a_difference_not_an_offset(self):
        # A change of 0 F must map to 0 C, not to -17.78 C (the offset form).
        self.assertNotAlmostEqual(
            units.fahrenheit_change_to_celsius(0.0), -160.0 / 9.0)


class PpmToMgPerM3Tests(unittest.TestCase):
    def test_default_conditions_co2_like(self):
        # 1 ppm at 25 C, 101.325 kPa, M = 44 g/mol:
        # n/V = 101325 / (8.314462618 * 298.15) = 40.87 mol/m3
        # mass = 40.87e-6 mol/m3 * 44 g/mol = 1.7983e-3 g/m3 = 1.7983 mg/m3
        expected = 1.0 * 44.0 * 101.325 / (8.314462618 * 298.15)
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 44.0), expected, places=9)
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 44.0), 1.7983, places=3)

    def test_linear_in_ppm(self):
        one = units.ppm_to_mg_per_m3(1.0, 28.0)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(5.0, 28.0), 5 * one)

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(10.0, 16.0)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(10.0, 32.0), 2 * a)

    def test_zero_ppm_gives_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 44.0), 0.0)

    def test_scales_with_pressure(self):
        base = units.ppm_to_mg_per_m3(1.0, 44.0, p_kpa=101.325)
        half = units.ppm_to_mg_per_m3(1.0, 44.0, p_kpa=101.325 / 2)
        self.assertAlmostEqual(half, base / 2)

    def test_inversely_proportional_to_kelvin_temperature(self):
        at_0 = units.ppm_to_mg_per_m3(1.0, 44.0, t_c=0.0)
        at_100 = units.ppm_to_mg_per_m3(1.0, 44.0, t_c=100.0)
        self.assertAlmostEqual(at_100 / at_0, 273.15 / 373.15, places=9)

    def test_explicit_arguments_match_defaults(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(3.0, 18.0),
            units.ppm_to_mg_per_m3(3.0, 18.0, t_c=25.0, p_kpa=101.325))


class WindComponentsTests(unittest.TestCase):
    # direction_deg is where the wind blows FROM. A wind from the north
    # blows toward the south, so v < 0; a wind from the east blows west,
    # so u < 0.

    def test_wind_from_north(self):
        u, v = units.wind_components(10.0, 0.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, -10.0)

    def test_wind_from_east(self):
        u, v = units.wind_components(10.0, 90.0)
        self.assertAlmostEqual(u, -10.0)
        self.assertAlmostEqual(v, 0.0)

    def test_wind_from_south(self):
        u, v = units.wind_components(10.0, 180.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, 10.0)

    def test_wind_from_west(self):
        u, v = units.wind_components(10.0, 270.0)
        self.assertAlmostEqual(u, 10.0)
        self.assertAlmostEqual(v, 0.0)

    def test_diagonal_from_northeast(self):
        # Wind from NE blows toward SW: both components negative.
        u, v = units.wind_components(2.0, 45.0)
        self.assertAlmostEqual(u, -math.sqrt(2.0))
        self.assertAlmostEqual(v, -math.sqrt(2.0))

    def test_speed_is_preserved(self):
        for direction in (0.0, 30.0, 123.4, 271.0, 359.0):
            u, v = units.wind_components(7.5, direction)
            self.assertAlmostEqual(math.hypot(u, v), 7.5)

    def test_zero_speed(self):
        u, v = units.wind_components(0.0, 200.0)
        self.assertAlmostEqual(u, 0.0)
        self.assertAlmostEqual(v, 0.0)

    def test_returns_pair(self):
        result = units.wind_components(1.0, 10.0)
        self.assertEqual(len(result), 2)


class ActivityAfterTests(unittest.TestCase):
    def test_no_time_elapsed(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 5.0, 0.0), 1000.0)

    def test_one_half_life(self):
        # half-life 2 h = 120 min
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0)

    def test_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 120.0), 200.0)

    def test_fractional_half_life(self):
        # 30 min is a quarter of a 2 h half-life: 0.5 ** 0.25
        self.assertAlmostEqual(
            units.activity_after(1.0, 2.0, 30.0), 0.5 ** 0.25)

    def test_minutes_converted_to_hours(self):
        # Half-life 1 h, 60 min elapsed = one half-life.
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 60.0), 50.0)

    def test_monotonically_decreasing(self):
        values = [units.activity_after(100.0, 3.0, t) for t in (0, 30, 60, 300)]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_zero_activity(self):
        self.assertAlmostEqual(units.activity_after(0.0, 1.0, 50.0), 0.0)


if __name__ == "__main__":
    unittest.main()
