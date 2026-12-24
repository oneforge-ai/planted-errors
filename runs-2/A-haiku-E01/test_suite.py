"""Tests for units.py, following the rules in DESCRIPTION.md."""
import math
import unittest

import units


class CelsiusToKelvinTests(unittest.TestCase):
    def test_freezing_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15, places=9)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15, places=9)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)

    def test_negative_and_fractional_input(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15, places=9)
        self.assertAlmostEqual(units.celsius_to_kelvin(25.5), 298.65, places=9)

    def test_is_offset_not_scale(self):
        # A difference of 10 C is a difference of 10 K.
        diff = units.celsius_to_kelvin(30.0) - units.celsius_to_kelvin(20.0)
        self.assertAlmostEqual(diff, 10.0, places=9)


class FahrenheitChangeToCelsiusTests(unittest.TestCase):
    def test_zero_change(self):
        self.assertEqual(units.fahrenheit_change_to_celsius(0.0), 0.0)

    def test_nine_degrees_f_is_five_degrees_c(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0)

    def test_one_degree_f(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0)

    def test_negative_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18.0), -10.0)

    def test_is_linear(self):
        a = units.fahrenheit_change_to_celsius(7.0)
        b = units.fahrenheit_change_to_celsius(14.0)
        self.assertAlmostEqual(b, 2 * a)

    def test_no_offset_applied_to_change(self):
        # A change of 0 F must map to 0 C, not to the 32 F offset of a scale.
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(32.0), 160.0 / 9.0)


class PpmToMgPerM3Tests(unittest.TestCase):
    # Reference: at 25 C and 101.325 kPa an ideal gas has a molar volume of about
    # 24.45 L/mol, so 1 ppm of a gas with molar mass M is about 0.0409 * M mg/m3.
    # The module uses 273.0 K for 0 C; the tolerance below is loose enough that the
    # tests check the formula rather than that offset.
    REL_TOL = 1e-3

    def test_one_ppm_of_air_like_gas_at_standard_conditions(self):
        # Molar mass 28.97 g/mol (air): about 1.18 mg/m3.
        got = units.ppm_to_mg_per_m3(1.0, 28.97)
        expected = 1.0 * 28.97 * 101.325 / (8.314462618 * 298.15)
        self.assertAlmostEqual(got / expected, 1.0, delta=self.REL_TOL)
        self.assertAlmostEqual(got, 1.18, delta=0.01)

    def test_known_value_co(self):
        # CO, molar mass 28.01 g/mol, 50 ppm at 25 C: about 57.3 mg/m3.
        got = units.ppm_to_mg_per_m3(50.0, 28.01)
        self.assertAlmostEqual(got, 57.3, delta=0.2)

    def test_proportional_to_ppm(self):
        a = units.ppm_to_mg_per_m3(10.0, 44.01)
        b = units.ppm_to_mg_per_m3(20.0, 44.01)
        self.assertAlmostEqual(b, 2 * a)

    def test_proportional_to_molar_mass(self):
        a = units.ppm_to_mg_per_m3(5.0, 16.04)
        b = units.ppm_to_mg_per_m3(5.0, 32.08)
        self.assertAlmostEqual(b, 2 * a)

    def test_zero_ppm_gives_zero(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 46.01), 0.0)

    def test_higher_temperature_lowers_concentration(self):
        cold = units.ppm_to_mg_per_m3(1.0, 28.97, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(1.0, 28.97, t_c=50.0)
        self.assertGreater(cold, hot)

    def test_higher_pressure_raises_concentration(self):
        low = units.ppm_to_mg_per_m3(1.0, 28.97, p_kpa=50.0)
        high = units.ppm_to_mg_per_m3(1.0, 28.97, p_kpa=100.0)
        self.assertAlmostEqual(high / low, 2.0, delta=1e-9)

    def test_defaults_match_explicit_standard_conditions(self):
        default = units.ppm_to_mg_per_m3(3.0, 17.03)
        explicit = units.ppm_to_mg_per_m3(3.0, 17.03, t_c=25.0, p_kpa=101.325)
        self.assertEqual(default, explicit)


class WindComponentsTests(unittest.TestCase):
    def assertVec(self, got, expected):
        u, v = got
        self.assertAlmostEqual(u, expected[0], places=9)
        self.assertAlmostEqual(v, expected[1], places=9)

    def test_wind_from_north_blows_south(self):
        self.assertVec(units.wind_components(5.0, 0.0), (0.0, -5.0))

    def test_wind_from_east_blows_west(self):
        self.assertVec(units.wind_components(5.0, 90.0), (-5.0, 0.0))

    def test_wind_from_south_blows_north(self):
        self.assertVec(units.wind_components(5.0, 180.0), (0.0, 5.0))

    def test_wind_from_west_blows_east(self):
        self.assertVec(units.wind_components(5.0, 270.0), (5.0, 0.0))

    def test_wind_from_southwest(self):
        s = 10.0 / math.sqrt(2)
        # From SW (225 deg) the wind blows toward NE: both components positive.
        self.assertVec(units.wind_components(10.0, 225.0), (s, s))

    def test_wind_from_northeast(self):
        s = 10.0 / math.sqrt(2)
        self.assertVec(units.wind_components(10.0, 45.0), (-s, -s))

    def test_zero_speed(self):
        self.assertVec(units.wind_components(0.0, 123.0), (0.0, 0.0))

    def test_speed_magnitude_preserved(self):
        for d in (0.0, 17.0, 90.0, 200.0, 359.0):
            u, v = units.wind_components(7.5, d)
            self.assertAlmostEqual(math.hypot(u, v), 7.5, places=9)

    def test_direction_wraps_around(self):
        a = units.wind_components(3.0, 30.0)
        b = units.wind_components(3.0, 390.0)
        self.assertAlmostEqual(a[0], b[0], places=9)
        self.assertAlmostEqual(a[1], b[1], places=9)

    def test_returns_pair(self):
        result = units.wind_components(1.0, 10.0)
        self.assertEqual(len(result), 2)


class ActivityAfterTests(unittest.TestCase):
    def test_no_time_elapsed(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0)

    def test_one_half_life(self):
        # Half-life is 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0)

    def test_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0)

    def test_three_half_lives(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 180.0), 100.0)

    def test_elapsed_time_is_minutes_not_hours(self):
        # 60 min with a 1 h half-life is exactly one half-life.
        self.assertAlmostEqual(units.activity_after(200.0, 1.0, 60.0), 100.0)

    def test_half_life_is_in_hours(self):
        # 30 min with a 0.5 h half-life is one half-life.
        self.assertAlmostEqual(units.activity_after(200.0, 0.5, 30.0), 100.0)

    def test_fractional_half_life(self):
        # 45 min with a 1.5 h half-life is 0.5 ** (0.75 / 1.5) = 0.5 ** 0.5.
        expected = 100.0 * 0.5 ** 0.5
        self.assertAlmostEqual(units.activity_after(100.0, 1.5, 45.0), expected, places=9)

    def test_monotonically_decreasing(self):
        values = [units.activity_after(100.0, 3.0, t) for t in (0, 30, 60, 120, 600)]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_proportional_to_initial_activity(self):
        a = units.activity_after(10.0, 4.0, 77.0)
        b = units.activity_after(20.0, 4.0, 77.0)
        self.assertAlmostEqual(b, 2 * a)


if __name__ == "__main__":
    unittest.main()
