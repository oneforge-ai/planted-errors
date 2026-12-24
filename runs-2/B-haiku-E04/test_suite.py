"""Tests for units.py, written from DESCRIPTION.md.

Expected values come from the documented behaviour and standard physics:
- celsius_to_kelvin adds 273.15.
- fahrenheit_change_to_celsius scales a temperature *difference* by 5/9
  (no 32-degree offset, since it converts a change).
- ppm_to_mg_per_m3 uses mg/m3 = ppm * M * P / (R * T), with M in g/mol,
  P in kPa, T in K, R = 8.314462618 kPa*L/(mol*K).
- wind_components uses the meteorological convention: direction_deg is the
  bearing the wind blows FROM (0 = from north, 90 = from east). The wind
  therefore blows toward the opposite bearing, so u = -s*sin(d), v = -s*cos(d).
- activity_after uses A = A0 * 0.5 ** (elapsed_min / (60 * half_life_h)).
"""

import math
import unittest

import units


R_KPA_L_PER_MOL_K = 8.314462618


class TestCelsiusToKelvin(unittest.TestCase):

    def test_freezing_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15, places=9)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15, places=9)

    def test_room_temperature(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(25.0), 298.15, places=9)

    def test_negative_temperature(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15, places=9)

    def test_is_offset_not_scale(self):
        # Difference of 10 C must be a difference of 10 K.
        a = units.celsius_to_kelvin(10.0)
        b = units.celsius_to_kelvin(20.0)
        self.assertAlmostEqual(b - a, 10.0, places=9)


class TestFahrenheitChangeToCelsius(unittest.TestCase):

    def test_zero_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0.0), 0.0, places=9)

    def test_nine_f_is_five_c(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0, places=9)

    def test_one_f_is_five_ninths_c(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0, places=9)

    def test_negative_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18.0), -10.0, places=9)

    def test_no_32_degree_offset(self):
        # A change of 32 F is 17.777... C, not 0 C (the offset applies to
        # absolute temperatures only).
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(32.0),
                               32.0 * 5.0 / 9.0, places=9)
        self.assertNotAlmostEqual(units.fahrenheit_change_to_celsius(32.0), 0.0, places=3)

    def test_linear(self):
        a = units.fahrenheit_change_to_celsius(3.0)
        b = units.fahrenheit_change_to_celsius(6.0)
        self.assertAlmostEqual(b, 2.0 * a, places=9)


class TestPpmToMgPerM3(unittest.TestCase):

    @staticmethod
    def expected(ppm, molar_mass, t_c=25.0, p_kpa=101.325):
        return ppm * molar_mass * p_kpa / (R_KPA_L_PER_MOL_K * (t_c + 273.15))

    def test_co_at_defaults(self):
        # CO, M = 28.01 g/mol, 1 ppm at 25 C and 101.325 kPa is about 1.145 mg/m3.
        got = units.ppm_to_mg_per_m3(1.0, 28.01)
        self.assertAlmostEqual(got, self.expected(1.0, 28.01), delta=1e-3)
        self.assertAlmostEqual(got, 1.1448, delta=2e-3)

    def test_explicit_defaults_match_default_call(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(5.0, 44.01),
            units.ppm_to_mg_per_m3(5.0, 44.01, t_c=25.0, p_kpa=101.325),
            places=12,
        )

    def test_explicit_values(self):
        got = units.ppm_to_mg_per_m3(10.0, 64.07, t_c=0.0, p_kpa=100.0)
        self.assertAlmostEqual(got, self.expected(10.0, 64.07, 0.0, 100.0), delta=1e-6)

    def test_zero_ppm_gives_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 28.01), 0.0, places=12)

    def test_linear_in_ppm(self):
        a = units.ppm_to_mg_per_m3(2.0, 28.01)
        b = units.ppm_to_mg_per_m3(6.0, 28.01)
        self.assertAlmostEqual(b, 3.0 * a, delta=1e-9)

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(2.0, 16.0)
        b = units.ppm_to_mg_per_m3(2.0, 32.0)
        self.assertAlmostEqual(b, 2.0 * a, delta=1e-9)

    def test_proportional_to_pressure(self):
        a = units.ppm_to_mg_per_m3(1.0, 28.01, p_kpa=50.0)
        b = units.ppm_to_mg_per_m3(1.0, 28.01, p_kpa=100.0)
        self.assertAlmostEqual(b, 2.0 * a, delta=1e-9)

    def test_inversely_proportional_to_absolute_temperature(self):
        # Same pressure, mass, ppm: doubling T in kelvin halves the result.
        t1_c = 26.85   # 300.00 K
        t2_c = 326.85  # 600.00 K
        a = units.ppm_to_mg_per_m3(1.0, 28.01, t_c=t1_c)
        b = units.ppm_to_mg_per_m3(1.0, 28.01, t_c=t2_c)
        self.assertAlmostEqual(a / b, 2.0, delta=1e-9)

    def test_one_ppm_of_molar_volume_gives_about_one(self):
        # Molar volume at 25 C, 1 atm is about 24.45 L/mol, so 1 ppm of a
        # gas with M = 24.45 g/mol is about 1 mg/m3.
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1.0, 24.45), 1.0, delta=5e-3)


class TestWindComponents(unittest.TestCase):

    def assertVec(self, got, want, places=9):
        self.assertEqual(len(got), 2)
        self.assertAlmostEqual(got[0], want[0], places=places)
        self.assertAlmostEqual(got[1], want[1], places=places)

    def test_from_north_blows_south(self):
        # Wind from north (0 deg) blows toward the south: v negative, u zero.
        self.assertVec(units.wind_components(10.0, 0.0), (0.0, -10.0))

    def test_from_east_blows_west(self):
        self.assertVec(units.wind_components(10.0, 90.0), (-10.0, 0.0))

    def test_from_south_blows_north(self):
        self.assertVec(units.wind_components(10.0, 180.0), (0.0, 10.0))

    def test_from_west_blows_east(self):
        self.assertVec(units.wind_components(10.0, 270.0), (10.0, 0.0))

    def test_diagonal(self):
        s = 10.0 / math.sqrt(2.0)
        # From north-east (45 deg): blows toward south-west.
        self.assertVec(units.wind_components(10.0, 45.0), (-s, -s))

    def test_zero_speed(self):
        self.assertVec(units.wind_components(0.0, 123.0), (0.0, 0.0))

    def test_speed_magnitude_preserved(self):
        for d in (0.0, 17.0, 90.0, 200.0, 359.0):
            u, v = units.wind_components(7.5, d)
            self.assertAlmostEqual(math.hypot(u, v), 7.5, places=9)

    def test_direction_wraps_at_360(self):
        self.assertVec(units.wind_components(4.0, 360.0),
                       units.wind_components(4.0, 0.0))

    def test_returns_pair(self):
        result = units.wind_components(3.0, 30.0)
        self.assertEqual(len(result), 2)


class TestActivityAfter(unittest.TestCase):

    def test_zero_elapsed_returns_initial(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0, places=9)

    def test_one_half_life_halves(self):
        # Half-life 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0, places=6)

    def test_two_half_lives_quarter(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0, places=6)

    def test_three_half_lives_eighth(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 180.0), 100.0, places=6)

    def test_units_hours_vs_minutes(self):
        # Half-life 1 h, elapsed 60 min: exactly one half-life.
        # A bug that mixes units would give almost zero here.
        self.assertAlmostEqual(units.activity_after(1.0, 1.0, 60.0), 0.5, places=9)

    def test_fractional_half_life(self):
        # Quarter of a half-life: A0 * 0.5 ** 0.25.
        got = units.activity_after(1000.0, 1.0, 15.0)
        self.assertAlmostEqual(got, 1000.0 * 0.5 ** 0.25, places=6)

    def test_matches_exponential_form(self):
        a0, t_half_h, t_min = 5.0e4, 5.27, 333.0
        lam = math.log(2.0) / (t_half_h * 60.0)
        self.assertAlmostEqual(units.activity_after(a0, t_half_h, t_min),
                               a0 * math.exp(-lam * t_min), delta=1e-6)

    def test_monotonic_decrease(self):
        values = [units.activity_after(100.0, 3.0, t) for t in (0.0, 30.0, 90.0, 400.0)]
        for earlier, later in zip(values, values[1:]):
            self.assertGreater(earlier, later)

    def test_scales_with_initial_activity(self):
        a = units.activity_after(1.0, 4.0, 77.0)
        b = units.activity_after(10.0, 4.0, 77.0)
        self.assertAlmostEqual(b, 10.0 * a, places=9)


if __name__ == "__main__":
    unittest.main()
