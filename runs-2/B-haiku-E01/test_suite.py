"""Unit tests for units.py, written from DESCRIPTION.md.

Expected values come from the physics in the description:
- celsius_to_kelvin: K = C + 273.15
- fahrenheit_change_to_celsius: dC = dF * 5/9
- ppm_to_mg_per_m3: ideal gas, mg/m3 = ppm * M * p_kPa / (R * T_K),
  with R = 8.314462618 (kPa*L/(mol*K) gives the same result via molar volume)
- wind_components: direction is where the wind blows FROM (meteorological
  convention), so u = -speed * sin(dir), v = -speed * cos(dir)
- activity_after: A = A0 * 0.5 ** (elapsed_min / 60 / half_life_h)
"""

import math
import unittest

import units


R_GAS = 8.314462618  # J/(mol*K)


class TestCelsiusToKelvin(unittest.TestCase):
    def test_freezing_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15, places=9)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15, places=9)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)

    def test_negative_temperature(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15, places=9)

    def test_integer_input(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(25), 298.15, places=9)

    def test_returns_number(self):
        self.assertIsInstance(units.celsius_to_kelvin(10.0), (int, float))


class TestFahrenheitChangeToCelsius(unittest.TestCase):
    def test_zero_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0.0), 0.0, places=9)

    def test_nine_f_is_five_c(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0, places=9)

    def test_one_f_is_five_ninths_c(self):
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0, places=9
        )

    def test_negative_change(self):
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(-18.0), -10.0, places=9
        )

    def test_is_linear(self):
        a = units.fahrenheit_change_to_celsius(3.0)
        b = units.fahrenheit_change_to_celsius(6.0)
        self.assertAlmostEqual(b, 2 * a, places=9)

    def test_does_not_apply_offset(self):
        # A change of 0 F must be 0 C, not -17.78 C as an absolute conversion would give.
        self.assertNotAlmostEqual(
            units.fahrenheit_change_to_celsius(0.0), -160.0 / 9.0, places=3
        )


class TestPpmToMgPerM3(unittest.TestCase):
    def _expected(self, ppm, molar_mass, t_c, p_kpa):
        t_k = t_c + 273.15
        return ppm * molar_mass * p_kpa / (R_GAS * t_k)

    def test_one_ppm_co_at_standard_conditions(self):
        # CO, M = 28.01 g/mol, 25 C, 101.325 kPa: about 1.145 mg/m3 per ppm.
        got = units.ppm_to_mg_per_m3(1.0, 28.01)
        self.assertAlmostEqual(got, self._expected(1.0, 28.01, 25.0, 101.325), delta=1e-3)
        self.assertAlmostEqual(got, 1.145, delta=2e-3)

    def test_one_ppm_at_24_45_l_per_mol_molar_volume(self):
        # At 25 C and 1 atm the molar volume is ~24.45 L/mol, so
        # 1 ppm of a gas with M = 24.45 g/mol is ~1 mg/m3.
        got = units.ppm_to_mg_per_m3(1.0, 24.45)
        self.assertAlmostEqual(got, 1.0, delta=1e-3)

    def test_default_arguments_match_explicit_values(self):
        default = units.ppm_to_mg_per_m3(50.0, 44.01)
        explicit = units.ppm_to_mg_per_m3(50.0, 44.01, t_c=25.0, p_kpa=101.325)
        self.assertAlmostEqual(default, explicit, places=12)

    def test_matches_formula_at_other_temperature_and_pressure(self):
        got = units.ppm_to_mg_per_m3(10.0, 64.07, t_c=0.0, p_kpa=90.0)
        self.assertAlmostEqual(got, self._expected(10.0, 64.07, 0.0, 90.0), delta=1e-3)

    def test_zero_ppm_gives_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 28.01), 0.0, places=12)

    def test_linear_in_ppm(self):
        a = units.ppm_to_mg_per_m3(5.0, 28.01)
        b = units.ppm_to_mg_per_m3(10.0, 28.01)
        self.assertAlmostEqual(b, 2 * a, delta=1e-9)

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(5.0, 16.0)
        b = units.ppm_to_mg_per_m3(5.0, 32.0)
        self.assertAlmostEqual(b, 2 * a, delta=1e-9)

    def test_linear_in_pressure(self):
        a = units.ppm_to_mg_per_m3(5.0, 28.01, p_kpa=50.0)
        b = units.ppm_to_mg_per_m3(5.0, 28.01, p_kpa=100.0)
        self.assertAlmostEqual(b, 2 * a, delta=1e-9)

    def test_inverse_in_absolute_temperature(self):
        # Same pressure: the value scales with 1/T_K.
        cold = units.ppm_to_mg_per_m3(5.0, 28.01, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(5.0, 28.01, t_c=100.0)
        self.assertAlmostEqual(cold / hot, 373.15 / 273.15, places=3)


class TestWindComponents(unittest.TestCase):
    def assertVector(self, got, expected, places=9):
        self.assertEqual(len(got), 2)
        self.assertAlmostEqual(got[0], expected[0], places=places)
        self.assertAlmostEqual(got[1], expected[1], places=places)

    def test_wind_from_north_blows_south(self):
        # From 0 deg (north): blows toward the south, so v is negative.
        self.assertVector(units.wind_components(10.0, 0.0), (0.0, -10.0))

    def test_wind_from_east_blows_west(self):
        self.assertVector(units.wind_components(10.0, 90.0), (-10.0, 0.0))

    def test_wind_from_south_blows_north(self):
        self.assertVector(units.wind_components(10.0, 180.0), (0.0, 10.0))

    def test_wind_from_west_blows_east(self):
        self.assertVector(units.wind_components(10.0, 270.0), (10.0, 0.0))

    def test_diagonal_direction(self):
        s = 10.0 / math.sqrt(2)
        self.assertVector(units.wind_components(10.0, 45.0), (-s, -s))

    def test_zero_speed(self):
        self.assertVector(units.wind_components(0.0, 123.0), (0.0, 0.0))

    def test_speed_magnitude_preserved(self):
        u, v = units.wind_components(7.5, 37.0)
        self.assertAlmostEqual(math.hypot(u, v), 7.5, places=9)

    def test_returns_pair(self):
        result = units.wind_components(3.0, 200.0)
        self.assertEqual(len(result), 2)


class TestActivityAfter(unittest.TestCase):
    def test_no_elapsed_time(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0, places=9)

    def test_one_half_life(self):
        # half-life 2 h = 120 min
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0, places=9)

    def test_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0, places=9)

    def test_three_half_lives(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 180.0), 100.0, places=9)

    def test_fractional_half_life(self):
        # 30 min elapsed with a 1 h half-life: A0 * 0.5 ** 0.5
        self.assertAlmostEqual(
            units.activity_after(100.0, 1.0, 30.0), 100.0 * 0.5 ** 0.5, places=9
        )

    def test_decreases_with_time(self):
        a = units.activity_after(500.0, 3.0, 10.0)
        b = units.activity_after(500.0, 3.0, 20.0)
        self.assertLess(b, a)

    def test_scales_with_initial_activity(self):
        a = units.activity_after(100.0, 5.0, 77.0)
        b = units.activity_after(300.0, 5.0, 77.0)
        self.assertAlmostEqual(b, 3 * a, places=9)

    def test_elapsed_time_is_minutes_not_hours(self):
        # 1 h half-life, 60 min elapsed is exactly one half-life.
        self.assertAlmostEqual(units.activity_after(64.0, 1.0, 60.0), 32.0, places=9)


if __name__ == "__main__":
    unittest.main()
