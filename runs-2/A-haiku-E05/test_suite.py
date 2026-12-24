"""Tests for units.py, written against the rules in DESCRIPTION.md."""
import math
import unittest

import units


class TestCelsiusToKelvin(unittest.TestCase):
    def test_freezing_point(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15)

    def test_boiling_point(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0)

    def test_negative_value(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15)


class TestFahrenheitChangeToCelsius(unittest.TestCase):
    def test_zero_change(self):
        self.assertEqual(units.fahrenheit_change_to_celsius(0.0), 0.0)

    def test_nine_degrees_is_five(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0)

    def test_eighteen_degrees_is_ten(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(18.0), 10.0)

    def test_negative_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-9.0), -5.0)

    def test_is_difference_not_offset(self):
        # A change of 1 F is 5/9 C; the 32 F offset must not be applied.
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0)


class TestPpmToMgPerM3(unittest.TestCase):
    def test_zero_ppm(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 28.96), 0.0)

    def test_one_ppm_at_default_conditions(self):
        # 1 ppm of a 28.96 g/mol gas at 25 C and 101.325 kPa
        expected = 28.96 * 101.325 / (8.314462618 * 298.15)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1.0, 28.96), expected, places=9)
        self.assertAlmostEqual(expected, 1.1838, places=3)

    def test_scales_linearly_with_ppm(self):
        one = units.ppm_to_mg_per_m3(1.0, 44.01)
        ten = units.ppm_to_mg_per_m3(10.0, 44.01)
        self.assertAlmostEqual(ten, 10.0 * one, places=9)

    def test_scales_linearly_with_molar_mass(self):
        a = units.ppm_to_mg_per_m3(5.0, 16.04)
        b = units.ppm_to_mg_per_m3(5.0, 32.08)
        self.assertAlmostEqual(b, 2.0 * a, places=9)

    def test_scales_with_pressure(self):
        a = units.ppm_to_mg_per_m3(1.0, 28.0, p_kpa=101.325)
        b = units.ppm_to_mg_per_m3(1.0, 28.0, p_kpa=2 * 101.325)
        self.assertAlmostEqual(b, 2.0 * a, places=9)

    def test_temperature_is_celsius(self):
        # Higher temperature means lower mass concentration (ideal gas).
        # At 0 C the value must equal the formula with T = 273.15 K.
        expected = 28.0 * 101.325 / (8.314462618 * 273.15)
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 28.0, t_c=0.0), expected, places=9
        )

    def test_higher_temperature_gives_lower_concentration(self):
        cold = units.ppm_to_mg_per_m3(1.0, 28.0, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(1.0, 28.0, t_c=50.0)
        self.assertLess(hot, cold)


class TestWindComponents(unittest.TestCase):
    # direction_deg is where the wind blows FROM.

    def assertVector(self, got, expected):
        self.assertAlmostEqual(got[0], expected[0], places=9)
        self.assertAlmostEqual(got[1], expected[1], places=9)

    def test_from_north_blows_south(self):
        self.assertVector(units.wind_components(10.0, 0.0), (0.0, -10.0))

    def test_from_east_blows_west(self):
        self.assertVector(units.wind_components(10.0, 90.0), (-10.0, 0.0))

    def test_from_south_blows_north(self):
        self.assertVector(units.wind_components(10.0, 180.0), (0.0, 10.0))

    def test_from_west_blows_east(self):
        self.assertVector(units.wind_components(10.0, 270.0), (10.0, 0.0))

    def test_from_southwest(self):
        s = 10.0 / math.sqrt(2)
        self.assertVector(units.wind_components(10.0, 225.0), (s, s))

    def test_zero_speed(self):
        self.assertVector(units.wind_components(0.0, 123.0), (0.0, 0.0))

    def test_speed_magnitude_preserved(self):
        u, v = units.wind_components(7.5, 37.0)
        self.assertAlmostEqual(math.hypot(u, v), 7.5, places=9)

    def test_returns_pair(self):
        result = units.wind_components(1.0, 45.0)
        self.assertEqual(len(result), 2)


class TestActivityAfter(unittest.TestCase):
    def test_no_elapsed_time(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0)

    def test_one_half_life_in_minutes(self):
        # Half-life 2 h = 120 min; after 120 min activity is halved.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0)

    def test_two_half_lives_in_minutes(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0)

    def test_fractional_half_life(self):
        # Half-life 0.5 h = 30 min; after 15 min activity is 1/sqrt(2).
        self.assertAlmostEqual(
            units.activity_after(100.0, 0.5, 15.0), 100.0 / math.sqrt(2), places=9
        )

    def test_elapsed_minutes_not_hours(self):
        # Half-life 1 h, elapsed 60 min: one half-life, so result is half.
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 60.0), 400.0)

    def test_decay_is_monotonic(self):
        a1 = units.activity_after(100.0, 3.0, 30.0)
        a2 = units.activity_after(100.0, 3.0, 90.0)
        self.assertLess(a2, a1)


if __name__ == "__main__":
    unittest.main()
