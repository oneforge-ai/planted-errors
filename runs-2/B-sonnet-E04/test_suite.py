"""Tests for units.py, written from the signatures and text in DESCRIPTION.md.

Expected values come from the standard physical definitions. Invalid input is
not tested, because the description does not say how it should be handled.
"""
import math
import unittest

import units

R = 8.314462618  # molar gas constant, J/(mol K)


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        cases = [(0.0, 273.15), (100.0, 373.15), (25.0, 298.15),
                 (-40.0, 233.15), (-273.15, 0.0)]
        for t_c, expected in cases:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), expected,
                                       places=9)


class FahrenheitChangeTest(unittest.TestCase):
    def test_changes_scale_without_offset(self):
        # A temperature *change* must not have the 32 degree offset applied.
        cases = [(0.0, 0.0), (9.0, 5.0), (18.0, 10.0), (-9.0, -5.0),
                 (32.0, 160.0 / 9.0), (1.0, 5.0 / 9.0)]
        for delta_f, expected in cases:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), expected,
                    places=9)


class PpmToMgPerM3Test(unittest.TestCase):
    def check(self, actual, ppm, molar_mass, t_c, p_kpa):
        # Ideal gas law. The relative tolerance allows a rounded gas constant
        # or molar volume (8.314, or 24.45 L/mol at 25 degC, 101.325 kPa).
        expected = ppm * molar_mass * p_kpa / (R * (t_c + 273.15))
        self.assertTrue(math.isclose(actual, expected, rel_tol=3e-4),
                        f"got {actual}, expected {expected}")

    def test_defaults(self):
        # Carbon monoxide at 25 degC and 101.325 kPa.
        self.check(units.ppm_to_mg_per_m3(1.0, 28.01), 1.0, 28.01,
                   25.0, 101.325)

    def test_temperature(self):
        for t_c in (-20.0, 0.0, 40.0):
            with self.subTest(t_c=t_c):
                self.check(units.ppm_to_mg_per_m3(10.0, 48.0, t_c=t_c),
                           10.0, 48.0, t_c, 101.325)

    def test_pressure(self):
        for p_kpa in (50.0, 80.0, 120.0):
            with self.subTest(p_kpa=p_kpa):
                self.check(units.ppm_to_mg_per_m3(10.0, 48.0, p_kpa=p_kpa),
                           10.0, 48.0, 25.0, p_kpa)

    def test_positional_order(self):
        self.check(units.ppm_to_mg_per_m3(400.0, 44.01, 10.0, 90.0),
                   400.0, 44.01, 10.0, 90.0)

    def test_zero(self):
        self.assertAlmostEqual(units.ppm_to_mg_per_m3(0.0, 44.01), 0.0)


class WindComponentsTest(unittest.TestCase):
    def check(self, speed, direction_deg, expected_u, expected_v):
        u, v = units.wind_components(speed, direction_deg)
        self.assertAlmostEqual(u, expected_u, places=9)
        self.assertAlmostEqual(v, expected_v, places=9)

    def test_cardinal_directions(self):
        # The direction is where the wind comes FROM, clockwise from north.
        cases = [(0, 0.0, -10.0), (90, -10.0, 0.0), (180, 0.0, 10.0),
                 (270, 10.0, 0.0), (360, 0.0, -10.0)]
        for direction, u, v in cases:
            with self.subTest(direction=direction):
                self.check(10.0, direction, u, v)

    def test_oblique_directions(self):
        # 30 degrees from an axis distinguishes sine from cosine.
        self.check(10.0, 30.0, -5.0, -5.0 * math.sqrt(3.0))
        self.check(10.0, 240.0, 5.0 * math.sqrt(3.0), 5.0)

    def test_calm(self):
        self.check(0.0, 123.0, 0.0, 0.0)


class ActivityAfterTest(unittest.TestCase):
    def check(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-9),
                        f"got {actual}, expected {expected}")

    def test_no_time(self):
        self.check(units.activity_after(1000.0, 6.0, 0.0), 1000.0)

    def test_half_lives_with_minutes(self):
        # Half-life is in hours, elapsed time in minutes.
        for minutes, expected in [(360.0, 500.0), (720.0, 250.0),
                                  (1080.0, 125.0)]:
            with self.subTest(minutes=minutes):
                self.check(units.activity_after(1000.0, 6.0, minutes),
                           expected)

    def test_partial_half_life(self):
        self.check(units.activity_after(1000.0, 2.0, 60.0),
                   1000.0 / math.sqrt(2.0))


if __name__ == "__main__":
    unittest.main()
