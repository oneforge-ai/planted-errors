"""Tests for units.py, based on the rules in DESCRIPTION.md."""
import math
import unittest

import units


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        for t_c, kelvin in [(0, 273.15), (100, 373.15), (-273.15, 0.0),
                            (-40, 233.15), (25.5, 298.65)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin)


class FahrenheitChangeTest(unittest.TestCase):
    def test_changes_have_no_32_degree_offset(self):
        for delta_f, delta_c in [(0, 0), (9, 5), (-18, -10), (1.8, 1.0),
                                 (32, 160 / 9)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c)


class PpmToMgPerM3Test(unittest.TestCase):
    # Molar volume of an ideal gas: 24.465 L/mol at 25 C and 101.325 kPa,
    # 22.414 L/mol at 0 C and 101.325 kPa.
    def test_defaults(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(1, 28.01), 28.01 / 24.465, places=4)

    def test_temperature(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(10, 44.01, t_c=0),
            10 * 44.01 / 22.414, places=2)

    def test_pressure_is_proportional(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(5, 48.0, p_kpa=50.6625),
            units.ppm_to_mg_per_m3(5, 48.0) / 2)

    def test_zero_mixing_ratio(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0, 28.01), 0)


class WindComponentsTest(unittest.TestCase):
    def check(self, speed, direction, u, v):
        got_u, got_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(got_u, u)
        self.assertAlmostEqual(got_v, v)

    def test_cardinal_directions(self):
        for direction, u, v in [(0, 0, -10), (90, -10, 0), (180, 0, 10),
                                (270, 10, 0), (360, 0, -10)]:
            with self.subTest(direction=direction):
                self.check(10, direction, u, v)

    def test_oblique_direction(self):
        # From 30 degrees: east and north parts differ, so a swap shows.
        self.check(10, 30, -5.0, -5.0 * math.sqrt(3))

    def test_calm(self):
        self.check(0, 123, 0, 0)


class ActivityAfterTest(unittest.TestCase):
    def test_no_elapsed_time(self):
        self.assertAlmostEqual(units.activity_after(500, 6, 0), 500)

    def test_one_half_life(self):
        # 2 h half-life, 120 min elapsed.
        self.assertAlmostEqual(units.activity_after(800, 2, 120), 400)

    def test_two_half_lives(self):
        self.assertAlmostEqual(units.activity_after(800, 0.5, 60), 200)

    def test_part_of_half_life(self):
        self.assertAlmostEqual(
            units.activity_after(1000, 1, 30), 1000 / math.sqrt(2))


if __name__ == "__main__":
    unittest.main()
