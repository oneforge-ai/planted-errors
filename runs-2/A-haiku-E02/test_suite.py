"""Tests for units.py, written against the rules in DESCRIPTION.md."""
import math
import unittest

import units


class TestCelsiusToKelvin(unittest.TestCase):
    def test_freezing_point(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0.0), 273.15)

    def test_absolute_zero(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-273.15), 0.0)

    def test_boiling_point(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(100.0), 373.15)

    def test_negative_and_fractional(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(-40.0), 233.15)
        self.assertAlmostEqual(units.celsius_to_kelvin(25.5), 298.65)

    def test_is_linear_offset(self):
        for t in (-50.0, 0.0, 12.3, 80.0):
            self.assertAlmostEqual(
                units.celsius_to_kelvin(t + 1.0) - units.celsius_to_kelvin(t), 1.0
            )


class TestFahrenheitChangeToCelsius(unittest.TestCase):
    # A temperature *change* has no zero offset: 9 F of change is 5 C of change.

    def test_zero_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(0.0), 0.0)

    def test_nine_degrees_is_five(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9.0), 5.0)

    def test_one_degree_is_five_ninths(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(1.0), 5.0 / 9.0)

    def test_negative_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(-18.0), -10.0)

    def test_is_proportional(self):
        # Doubling a change doubles the result.
        a = units.fahrenheit_change_to_celsius(7.0)
        b = units.fahrenheit_change_to_celsius(14.0)
        self.assertAlmostEqual(b, 2.0 * a)


class TestPpmToMgPerM3(unittest.TestCase):
    def test_co2_reference_value(self):
        # 1000 ppm CO2 (44.01 g/mol) at 25 C and 101.325 kPa is about 1.80 g/m3.
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1000.0, 44.01), 1798.8, delta=0.5
        )

    def test_formula_at_defaults(self):
        expected = 10.0 * 28.0 * 101.325 / (8.314462618 * 298.15)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(10.0, 28.0), expected, places=9)

    def test_explicit_conditions_match_formula(self):
        t_c, p_kpa = 0.0, 100.0
        expected = 5.0 * 64.0 * p_kpa / (8.314462618 * 273.15)
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(5.0, 64.0, t_c=t_c, p_kpa=p_kpa), expected, places=9
        )

    def test_zero_ppm(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 44.0), 0.0)

    def test_linear_in_ppm(self):
        a = units.ppm_to_mg_per_m3(3.0, 32.0)
        b = units.ppm_to_mg_per_m3(6.0, 32.0)
        self.assertAlmostEqual(b, 2.0 * a)

    def test_linear_in_molar_mass(self):
        a = units.ppm_to_mg_per_m3(3.0, 16.0)
        b = units.ppm_to_mg_per_m3(3.0, 32.0)
        self.assertAlmostEqual(b, 2.0 * a)

    def test_linear_in_pressure(self):
        a = units.ppm_to_mg_per_m3(3.0, 32.0, p_kpa=50.0)
        b = units.ppm_to_mg_per_m3(3.0, 32.0, p_kpa=100.0)
        self.assertAlmostEqual(b, 2.0 * a)

    def test_inverse_in_temperature_kelvin(self):
        # Same gas at 0 C and at 273.15 C (546.3 K) differs by the Kelvin ratio.
        cold = units.ppm_to_mg_per_m3(10.0, 30.0, t_c=0.0)
        hot = units.ppm_to_mg_per_m3(10.0, 30.0, t_c=273.15)
        self.assertAlmostEqual(cold / hot, 546.3 / 273.15, places=9)


class TestWindComponents(unittest.TestCase):
    # direction_deg is where the wind blows FROM, so the flow goes the opposite way.

    def assertVec(self, actual, expected):
        self.assertAlmostEqual(actual[0], expected[0], places=9)
        self.assertAlmostEqual(actual[1], expected[1], places=9)

    def test_from_north_blows_south(self):
        self.assertVec(units.wind_components(5.0, 0.0), (0.0, -5.0))

    def test_from_east_blows_west(self):
        self.assertVec(units.wind_components(5.0, 90.0), (-5.0, 0.0))

    def test_from_south_blows_north(self):
        self.assertVec(units.wind_components(5.0, 180.0), (0.0, 5.0))

    def test_from_west_blows_east(self):
        self.assertVec(units.wind_components(5.0, 270.0), (5.0, 0.0))

    def test_from_northeast(self):
        s = 2.0 * math.sqrt(0.5)
        self.assertVec(units.wind_components(2.0, 45.0), (-s, -s))

    def test_zero_speed(self):
        self.assertVec(units.wind_components(0.0, 123.0), (0.0, 0.0))

    def test_speed_magnitude_preserved(self):
        for d in (0.0, 17.0, 133.0, 300.0):
            u, v = units.wind_components(7.5, d)
            self.assertAlmostEqual(math.hypot(u, v), 7.5)

    def test_direction_wraps_360(self):
        self.assertVec(units.wind_components(4.0, 360.0), units.wind_components(4.0, 0.0))


class TestActivityAfter(unittest.TestCase):
    def test_no_time_elapsed(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 0.0), 1000.0)

    def test_one_half_life(self):
        # Half-life is 2 h = 120 min.
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 120.0), 500.0)

    def test_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(1000.0, 2.0, 240.0), 250.0)

    def test_minutes_not_hours(self):
        # 60 min with a 1 h half-life is exactly one half-life.
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 60.0), 400.0)

    def test_fractional_half_life(self):
        # 30 min with a 0.5 h half-life is one half-life.
        self.assertAlmostEqual(units.activity_after(80.0, 0.5, 30.0), 40.0)

    def test_quarter_after_two_half_lives_from_formula(self):
        expected = 300.0 * 0.5 ** (90.0 / 60.0 / 3.0)
        self.assertAlmostEqual(units.activity_after(300.0, 3.0, 90.0), expected)

    def test_monotonic_decrease(self):
        values = [units.activity_after(100.0, 5.0, m) for m in range(0, 600, 30)]
        self.assertTrue(all(a > b for a, b in zip(values, values[1:])))

    def test_zero_activity(self):
        self.assertAlmostEqual(units.activity_after(0.0, 4.0, 100.0), 0.0)


if __name__ == "__main__":
    unittest.main()
