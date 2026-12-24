"""Tests for units.py. Expected values follow DESCRIPTION.md and physics."""
import math
import unittest

import units


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        for t_c, kelvin in [(0.0, 273.15), (100.0, 373.15), (-273.15, 0.0),
                            (-40.0, 233.15), (25, 298.15)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin)


class FahrenheitChangeTest(unittest.TestCase):
    # A temperature change has no 32 degree offset: only the scale applies.
    def test_changes(self):
        for delta_f, delta_c in [(0.0, 0.0), (9.0, 5.0), (1.8, 1.0),
                                 (-18.0, -10.0), (32.0, 160.0 / 9.0)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c)


class PpmToMgPerM3Test(unittest.TestCase):
    # Molar volume of an ideal gas: 24.465 L/mol at 25 C and 101.325 kPa,
    # 22.414 L/mol at 0 C and 101.325 kPa.
    def test_defaults(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(1.0, 28.01),
                               28.01 / 24.465, places=4)

    def test_explicit_temperature(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(10.0, 44.009, t_c=0.0),
            10.0 * 44.009 / 22.414, places=2)

    def test_explicit_pressure(self):
        full = units.ppm_to_mg_per_m3(5.0, 48.0)
        half = units.ppm_to_mg_per_m3(5.0, 48.0, p_kpa=101.325 / 2)
        self.assertAlmostEqual(half, full / 2)

    def test_positional_order(self):
        self.assertAlmostEqual(
            units.ppm_to_mg_per_m3(2.0, 64.066, 0.0, 50.0),
            2.0 * 64.066 / 22.414 * 50.0 / 101.325, places=3)

    def test_zero(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 28.01), 0.0)


class WindComponentsTest(unittest.TestCase):
    def assertWind(self, speed, direction, u, v):
        got_u, got_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(got_u, u)
        self.assertAlmostEqual(got_v, v)

    def test_cardinal_directions(self):
        # A wind from the north blows toward the south, and so on.
        for direction, u, v in [(0, 0, -10), (90, -10, 0), (180, 0, 10),
                                (270, 10, 0), (360, 0, -10), (-90, 10, 0)]:
            with self.subTest(direction=direction):
                self.assertWind(10.0, direction, u, v)

    def test_oblique_direction(self):
        self.assertWind(10.0, 30.0, -5.0, -5.0 * math.sqrt(3))

    def test_calm(self):
        self.assertWind(0.0, 123.0, 0.0, 0.0)


class ActivityAfterTest(unittest.TestCase):
    def test_no_time(self):
        self.assertAlmostEqual(units.activity_after(800.0, 6.0, 0.0), 800.0)

    def test_half_lives_with_minutes(self):
        for minutes, activity in [(360, 400.0), (720, 200.0), (1080, 100.0)]:
            with self.subTest(minutes=minutes):
                self.assertAlmostEqual(
                    units.activity_after(800.0, 6.0, minutes), activity)

    def test_partial_half_life(self):
        self.assertAlmostEqual(units.activity_after(100.0, 2.0, 60.0),
                               100.0 / math.sqrt(2))


if __name__ == "__main__":
    unittest.main()
