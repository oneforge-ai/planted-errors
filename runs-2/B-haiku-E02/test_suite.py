"""Unit tests for units.py, written from DESCRIPTION.md.

Standard library only. Run with:  python -m unittest test_suite
"""

import math
import unittest

import units


# Gas constant in J/(mol K), used to check ppm -> mg/m3 conversions.
R_GAS = 8.314462618


def expected_mg_per_m3(ppm, molar_mass, t_c, p_kpa):
    """Reference value: mass concentration of an ideal gas.

    The gas volume fraction is ppm * 1e-6. The gas partial density is
    p * M / (R * T) in g/m3 (p in Pa, T in K). Multiply by 1000 for mg/m3.
    """
    p_pa = p_kpa * 1000.0
    t_k = t_c + 273.15
    return ppm * 1e-6 * p_pa * molar_mass / (R_GAS * t_k) * 1000.0


class TestCelsiusToKelvin(unittest.TestCase):

    def test_freezing_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15, places=9)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15, places=9)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)

    def test_negative_temperature(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15, places=9)

    def test_is_a_pure_offset(self):
        # Adding 1 degree C adds exactly 1 K.
        a = units.celsius_to_kelvin(12.5)
        b = units.celsius_to_kelvin(13.5)
        self.assertAlmostEqual(b - a, 1.0, places=9)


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

    def test_no_offset_applied(self):
        # A change is not an absolute temperature: 32 F is not 0 C here.
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(32.0), 32.0 * 5.0 / 9.0, places=9
        )

    def test_linear(self):
        a = units.fahrenheit_change_to_celsius(3.0)
        b = units.fahrenheit_change_to_celsius(6.0)
        self.assertAlmostEqual(b, 2.0 * a, places=9)


class TestPpmToMgPerM3(unittest.TestCase):

    def test_matches_ideal_gas_reference(self):
        # Carbon monoxide, 50 ppm, default conditions.
        got = units.ppm_to_mg_per_m3(50.0, 28.01)
        want = expected_mg_per_m3(50.0, 28.01, 25.0, 101.325)
        self.assertAlmostEqual(got, want, delta=want * 1e-3)

    def test_air_at_standard_conditions_is_about_1_18_mg_per_ppm(self):
        # 1 ppm of air (M = 28.97 g/mol) at 25 C and 101.325 kPa.
        got = units.ppm_to_mg_per_m3(1.0, 28.97)
        self.assertAlmostEqual(got, 1.18, delta=0.01)

    def test_explicit_defaults_match_implicit(self):
        a = units.ppm_to_mg_per_m3(10.0, 44.01)
        b = units.ppm_to_mg_per_m3(10.0, 44.01, t_c=25.0, p_kpa=101.325)
        self.assertAlmostEqual(a, b, places=9)

    def test_matches_reference_at_other_conditions(self):
        got = units.ppm_to_mg_per_m3(7.5, 64.07, t_c=0.0, p_kpa=90.0)
        want = expected_mg_per_m3(7.5, 64.07, 0.0, 90.0)
        self.assertAlmostEqual(got, want, delta=want * 1e-3)

    def test_zero_ppm_gives_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 28.97), 0.0, places=12)

    def test_linear_in_ppm(self):
        a = units.ppm_to_mg_per_m3(5.0, 28.97)
        b = units.ppm_to_mg_per_m3(10.0, 28.97)
        self.assertAlmostEqual(b, 2.0 * a, delta=abs(b) * 1e-9)

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(5.0, 16.04)
        b = units.ppm_to_mg_per_m3(5.0, 32.08)
        self.assertAlmostEqual(b, 2.0 * a, delta=abs(b) * 1e-9)

    def test_linear_in_pressure(self):
        a = units.ppm_to_mg_per_m3(5.0, 28.97, p_kpa=50.0)
        b = units.ppm_to_mg_per_m3(5.0, 28.97, p_kpa=100.0)
        self.assertAlmostEqual(b, 2.0 * a, delta=abs(b) * 1e-9)

    def test_inverse_in_absolute_temperature(self):
        # Density scales with 1/T in kelvin, not with 1/T in Celsius.
        # At 0 C (273.15 K) versus 273.15 C (546.3 K): ratio should be 2.
        cold = units.ppm_to_mg_per_m3(5.0, 28.97, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(5.0, 28.97, t_c=273.15)
        self.assertAlmostEqual(cold / hot, 2.0, delta=2.0 * 1e-3)

    def test_molar_mass_is_in_g_per_mol(self):
        # At 25 C and 101.325 kPa the molar volume is about 24.45 L/mol, so
        # 1 ppm of a gas with M = 24.45 g/mol is about 1 mg/m3.
        got = units.ppm_to_mg_per_m3(1.0, 24.45)
        self.assertAlmostEqual(got, 1.0, delta=0.01)


class TestWindComponents(unittest.TestCase):

    def returns_pair(self, speed, direction):
        result = units.wind_components(speed, direction)
        self.assertEqual(len(result), 2)
        return result

    def test_wind_from_north_blows_south(self):
        u, v = self.returns_pair(10.0, 0.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, -10.0, places=9)

    def test_wind_from_east_blows_west(self):
        u, v = self.returns_pair(10.0, 90.0)
        self.assertAlmostEqual(u, -10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_wind_from_south_blows_north(self):
        u, v = self.returns_pair(10.0, 180.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 10.0, places=9)

    def test_wind_from_west_blows_east(self):
        u, v = self.returns_pair(10.0, 270.0)
        self.assertAlmostEqual(u, 10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_diagonal_from_northeast(self):
        # From 45 deg (northeast) the wind blows toward the southwest.
        s = 8.0
        u, v = self.returns_pair(s, 45.0)
        self.assertAlmostEqual(u, -s / math.sqrt(2), places=9)
        self.assertAlmostEqual(v, -s / math.sqrt(2), places=9)

    def test_zero_speed_gives_zero_components(self):
        u, v = self.returns_pair(0.0, 123.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_speed_is_magnitude_of_components(self):
        for direction in (17.0, 99.0, 200.0, 333.0):
            u, v = self.returns_pair(6.5, direction)
            self.assertAlmostEqual(math.hypot(u, v), 6.5, places=9)

    def test_direction_360_same_as_0(self):
        u0, v0 = self.returns_pair(4.0, 0.0)
        u1, v1 = self.returns_pair(4.0, 360.0)
        self.assertAlmostEqual(u0, u1, places=9)
        self.assertAlmostEqual(v0, v1, places=9)


class TestActivityAfter(unittest.TestCase):

    def test_zero_elapsed_is_initial_activity(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0, places=9)

    def test_one_half_life_halves(self):
        # Half-life 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0, places=9)

    def test_two_half_lives_quarter(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0, places=9)

    def test_three_half_lives_eighth(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 180.0), 100.0, places=9)

    def test_partial_half_life(self):
        # 30 min with a 1 h half-life: factor 0.5 ** 0.5.
        got = units.activity_after(100.0, 1.0, 30.0)
        self.assertAlmostEqual(got, 100.0 * 0.5 ** 0.5, places=9)

    def test_elapsed_is_minutes_not_hours(self):
        # 60 min with a 1 h half-life must halve; if time were read as hours,
        # the result would be far smaller.
        self.assertAlmostEqual(units.activity_after(10.0, 1.0, 60.0), 5.0, places=9)

    def test_half_life_is_hours_not_minutes(self):
        # 60 min with a 1 h half-life halves; with a 1 min half-life it would
        # be essentially zero.
        got = units.activity_after(10.0, 1.0, 60.0)
        self.assertGreater(got, 4.9)

    def test_proportional_to_initial_activity(self):
        a = units.activity_after(100.0, 3.0, 45.0)
        b = units.activity_after(300.0, 3.0, 45.0)
        self.assertAlmostEqual(b, 3.0 * a, delta=abs(b) * 1e-9)

    def test_monotonically_decreasing(self):
        values = [units.activity_after(50.0, 4.0, t) for t in (0, 30, 60, 120, 600)]
        for earlier, later in zip(values, values[1:]):
            self.assertLess(later, earlier)

    def test_zero_initial_activity(self):
        self.assertAlmostEqual(units.activity_after(0.0, 5.0, 100.0), 0.0, places=12)


if __name__ == "__main__":
    unittest.main()
