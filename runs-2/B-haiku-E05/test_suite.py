"""Unit tests for units.py, written from DESCRIPTION.md.

The module is not available in this folder, so these tests were written
against the documented behaviour and have not been run.
"""

import math
import unittest

import units

# Universal gas constant, J/(mol K).
R = 8.314462618
ABS_ZERO_OFFSET = 273.15


class TestCelsiusToKelvin(unittest.TestCase):
    def test_freezing_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15, places=9)

    def test_boiling_point_of_water(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15, places=9)

    def test_room_temperature(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(25.0), 298.15, places=9)

    def test_negative_value(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0, places=9)

    def test_is_pure_offset(self):
        # A 1 degree step in Celsius is a 1 kelvin step.
        a = units.celsius_to_kelvin(10.0)
        b = units.celsius_to_kelvin(11.0)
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

    def test_180_f_is_100_c(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(180.0), 100.0, places=9)

    def test_negative_change(self):
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(-18.0), -10.0, places=9
        )

    def test_no_offset_applied(self):
        # A change of temperature has no 32 degree offset, so 32 F -> 17.777... C.
        self.assertAlmostEqual(
            units.fahrenheit_change_to_celsius(32.0), 160.0 / 9.0, places=9
        )


class TestPpmToMgPerM3(unittest.TestCase):
    def _expected(self, ppm, molar_mass, t_c, p_kpa):
        # Ideal gas: mg/m3 = ppm * M * p(kPa) / (R * T(K)).
        return ppm * molar_mass * p_kpa / (R * (t_c + ABS_ZERO_OFFSET))

    def test_known_molar_volume_at_25c_1atm(self):
        # At 25 C and 101.325 kPa the molar volume is about 24.465 L/mol,
        # so 1 ppm of a gas with M = 24.465 g/mol is about 1 mg/m3.
        result = units.ppm_to_mg_per_m3(1.0, 24.465)
        self.assertTrue(math.isclose(result, 1.0, rel_tol=1e-3), result)

    def test_default_arguments_match_explicit(self):
        default = units.ppm_to_mg_per_m3(10.0, 44.01)
        explicit = units.ppm_to_mg_per_m3(10.0, 44.01, t_c=25.0, p_kpa=101.325)
        self.assertAlmostEqual(default, explicit, places=9)

    def test_matches_ideal_gas_formula(self):
        cases = [
            (1.0, 28.96, 25.0, 101.325),
            (50.0, 44.01, 0.0, 101.325),
            (200.0, 16.04, 37.0, 95.0),
        ]
        for ppm, m, t, p in cases:
            with self.subTest(ppm=ppm, molar_mass=m, t_c=t, p_kpa=p):
                result = units.ppm_to_mg_per_m3(ppm, m, t_c=t, p_kpa=p)
                self.assertTrue(
                    math.isclose(result, self._expected(ppm, m, t, p), rel_tol=1e-3),
                    result,
                )

    def test_zero_ppm_gives_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 44.01), 0.0, places=12)

    def test_linear_in_ppm(self):
        a = units.ppm_to_mg_per_m3(10.0, 44.01)
        b = units.ppm_to_mg_per_m3(20.0, 44.01)
        self.assertTrue(math.isclose(b, 2 * a, rel_tol=1e-9))

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(10.0, 28.0)
        b = units.ppm_to_mg_per_m3(10.0, 56.0)
        self.assertTrue(math.isclose(b, 2 * a, rel_tol=1e-9))

    def test_linear_in_pressure(self):
        a = units.ppm_to_mg_per_m3(10.0, 44.01, p_kpa=50.0)
        b = units.ppm_to_mg_per_m3(10.0, 44.01, p_kpa=100.0)
        self.assertTrue(math.isclose(b, 2 * a, rel_tol=1e-9))

    def test_inverse_in_temperature_kelvin(self):
        # Higher temperature gives a lower mass concentration for the same ppm.
        cold = units.ppm_to_mg_per_m3(10.0, 44.01, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(10.0, 44.01, t_c=100.0)
        self.assertGreater(cold, hot)
        expected_ratio = (100.0 + ABS_ZERO_OFFSET) / ABS_ZERO_OFFSET
        self.assertTrue(math.isclose(cold / hot, expected_ratio, rel_tol=1e-9))


class TestWindComponents(unittest.TestCase):
    # Convention: direction is where the wind blows FROM.
    #   u (east component)  = -speed * sin(direction)
    #   v (north component) = -speed * cos(direction)

    def test_wind_from_north_blows_south(self):
        u, v = units.wind_components(10.0, 0.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, -10.0, places=9)

    def test_wind_from_south_blows_north(self):
        u, v = units.wind_components(10.0, 180.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 10.0, places=9)

    def test_wind_from_east_blows_west(self):
        u, v = units.wind_components(10.0, 90.0)
        self.assertAlmostEqual(u, -10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_wind_from_west_blows_east(self):
        u, v = units.wind_components(10.0, 270.0)
        self.assertAlmostEqual(u, 10.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_northeast_wind_blowing_from_45_degrees(self):
        # From the northeast, the wind blows toward the southwest.
        s = 8.0
        u, v = units.wind_components(s, 45.0)
        self.assertAlmostEqual(u, -s / math.sqrt(2), places=9)
        self.assertAlmostEqual(v, -s / math.sqrt(2), places=9)

    def test_zero_speed(self):
        u, v = units.wind_components(0.0, 123.0)
        self.assertAlmostEqual(u, 0.0, places=9)
        self.assertAlmostEqual(v, 0.0, places=9)

    def test_magnitude_preserved(self):
        for speed, d in [(3.5, 17.0), (12.0, 200.0), (7.2, 333.3)]:
            with self.subTest(speed=speed, direction=d):
                u, v = units.wind_components(speed, d)
                self.assertAlmostEqual(math.hypot(u, v), speed, places=9)

    def test_returns_pair(self):
        result = units.wind_components(5.0, 30.0)
        self.assertEqual(len(result), 2)


class TestActivityAfter(unittest.TestCase):
    def test_no_elapsed_time_gives_initial_activity(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0, places=9)

    def test_one_half_life_halves_activity(self):
        # Half-life is 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0, places=6)

    def test_two_half_lives_quarter_activity(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0, places=6)

    def test_three_half_lives_eighth_activity(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 180.0), 100.0, places=6)

    def test_elapsed_time_is_in_minutes_not_hours(self):
        # 60 minutes with a 1 h half-life is exactly one half-life.
        self.assertAlmostEqual(units.activity_after(100.0, 1.0, 60.0), 50.0, places=6)

    def test_general_formula(self):
        a0, t_half_h, t_min = 5.0e4, 6.5, 47.0
        expected = a0 * 0.5 ** ((t_min / 60.0) / t_half_h)
        self.assertTrue(
            math.isclose(units.activity_after(a0, t_half_h, t_min), expected, rel_tol=1e-9)
        )

    def test_activity_decreases_with_time(self):
        a = units.activity_after(1000.0, 3.0, 30.0)
        b = units.activity_after(1000.0, 3.0, 90.0)
        self.assertGreater(a, b)

    def test_linear_in_initial_activity(self):
        a = units.activity_after(100.0, 2.0, 75.0)
        b = units.activity_after(300.0, 2.0, 75.0)
        self.assertTrue(math.isclose(b, 3 * a, rel_tol=1e-9))


if __name__ == "__main__":
    unittest.main()
