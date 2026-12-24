"""Tests for units.py, with expected values taken from DESCRIPTION.md and physics."""
import math
import unittest

import units


class CelsiusToKelvinTests(unittest.TestCase):
    def test_known_points(self):
        # The kelvin scale is defined by T = t + 273.15.
        for t_c, kelvin in [(0.0, 273.15), (25.0, 298.15), (100.0, 373.15),
                            (-40.0, 233.15), (-273.15, 0.0)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin, places=9)


class FahrenheitChangeTests(unittest.TestCase):
    def test_changes_have_no_32_degree_offset(self):
        for delta_f, delta_c in [(0.0, 0.0), (9.0, 5.0), (1.8, 1.0),
                                 (-18.0, -10.0), (32.0, 160.0 / 9.0)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c, places=9)


class PpmToMassConcentrationTests(unittest.TestCase):
    # Molar volume of an ideal gas at 25 degC and 101.325 kPa, in L/mol.
    MOLAR_VOLUME_25C = 24.46540

    def test_default_conditions(self):
        for molar_mass in (28.010, 44.009, 47.997):
            with self.subTest(molar_mass=molar_mass):
                self.assertAlmostEqual(
                    units.ppm_to_mg_per_m3(1.0, molar_mass),
                    molar_mass / self.MOLAR_VOLUME_25C, places=5)

    def test_zero_celsius(self):
        # Molar volume at 0 degC and 101.325 kPa is 22.41397 L/mol.
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 44.009, t_c=0.0),
            44.009 / 22.41397, places=5)

    def test_proportional_to_ppm(self):
        one = units.ppm_to_mg_per_m3(1.0, 44.009)
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(420.0, 44.009), 420.0 * one)
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 44.009), 0.0)

    def test_proportional_to_pressure(self):
        full = units.ppm_to_mg_per_m3(5.0, 28.010, p_kpa=101.325)
        half = units.ppm_to_mg_per_m3(5.0, 28.010, p_kpa=101.325 / 2)
        self.assertAlmostEqual(half, full / 2)


class WindComponentsTests(unittest.TestCase):
    def assert_wind(self, speed, direction, u, v):
        got_u, got_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(got_u, u, places=9)
        self.assertAlmostEqual(got_v, v, places=9)

    def test_cardinal_directions(self):
        # The direction is where the wind comes from.
        for direction, u, v in [(0, 0, -10), (90, -10, 0), (180, 0, 10),
                                (270, 10, 0), (360, 0, -10)]:
            with self.subTest(direction=direction):
                self.assert_wind(10.0, direction, u, v)

    def test_oblique_direction(self):
        # From 030: blows toward the south-south-west.
        self.assert_wind(10.0, 30.0, -5.0, -5.0 * math.sqrt(3))

    def test_calm(self):
        self.assert_wind(0.0, 123.0, 0.0, 0.0)


class ActivityAfterTests(unittest.TestCase):
    def test_no_time_elapsed(self):
        self.assertEqual(units.activity_after(800.0, 6.0, 0.0), 800.0)

    def test_half_lives_with_minutes_and_hours(self):
        for minutes, expected in [(360.0, 400.0), (720.0, 200.0), (1080.0, 100.0)]:
            with self.subTest(minutes=minutes):
                self.assertAlmostEqual(
                    units.activity_after(800.0, 6.0, minutes), expected)

    def test_part_of_a_half_life(self):
        self.assertAlmostEqual(
            units.activity_after(800.0, 6.0, 180.0), 800.0 / math.sqrt(2))


if __name__ == "__main__":
    unittest.main()
