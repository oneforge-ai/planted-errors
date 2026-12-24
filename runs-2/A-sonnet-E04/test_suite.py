"""Tests for units.py. Expected values follow DESCRIPTION.md."""
import math
import unittest

import units


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        for t_c, kelvin in [(0, 273.15), (100, 373.15), (-273.15, 0.0), (-40, 233.15)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin)


class FahrenheitChangeTest(unittest.TestCase):
    def test_changes_have_no_offset(self):
        for delta_f, delta_c in [(0, 0.0), (9, 5.0), (-18, -10.0), (32, 160 / 9)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(units.fahrenheit_change_to_celsius(delta_f), delta_c)


class PpmToMassTest(unittest.TestCase):
    # Molar volumes of an ideal gas at 101.325 kPa, in L/mol.
    AT_25_C = 24.465
    AT_0_C = 22.414

    def test_defaults(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1.0, 28.01), 28.01 / self.AT_25_C, places=4)

    def test_temperature(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(10.0, 44.01, t_c=0.0), 440.1 / self.AT_0_C, places=3)

    def test_pressure_in_kpa(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(10.0, 44.01, p_kpa=50.6625),
            440.1 / self.AT_25_C / 2, places=3)

    def test_zero_ppm(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 48.0), 0.0)


class WindComponentsTest(unittest.TestCase):
    def check(self, speed, direction, u, v):
        got_u, got_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(got_u, u)
        self.assertAlmostEqual(got_v, v)

    def test_from_north_blows_south(self):
        self.check(10, 0, 0, -10)

    def test_from_east_blows_west(self):
        self.check(10, 90, -10, 0)

    def test_from_south_blows_north(self):
        self.check(10, 180, 0, 10)

    def test_from_west_blows_east(self):
        self.check(10, 270, 10, 0)

    def test_from_northeast_blows_southwest(self):
        c = 10 / math.sqrt(2)
        self.check(10, 45, -c, -c)

    def test_full_turn(self):
        self.check(10, 360, 0, -10)

    def test_calm(self):
        self.check(0, 123, 0, 0)


class ActivityAfterTest(unittest.TestCase):
    def test_no_time(self):
        self.assertAlmostEqual(units.activity_after(500.0, 6.0, 0), 500.0)

    def test_whole_half_lives(self):
        self.assertAlmostEqual(units.activity_after(800.0, 2.0, 120), 400.0)
        self.assertAlmostEqual(units.activity_after(800.0, 2.0, 360), 100.0)

    def test_part_of_a_half_life(self):
        self.assertAlmostEqual(units.activity_after(800.0, 1.0, 30), 800.0 / math.sqrt(2))


if __name__ == "__main__":
    unittest.main()
