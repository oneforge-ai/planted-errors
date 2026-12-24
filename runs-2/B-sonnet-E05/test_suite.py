"""Tests for units.py, written from DESCRIPTION.md.

Expected values come from the physics, not from any implementation.
Invalid inputs are not tested because the description does not define them.
"""
import math
import unittest

import units


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        cases = [(0.0, 273.15), (100.0, 373.15), (-273.15, 0.0),
                 (-40.0, 233.15), (25, 298.15)]
        for t_c, expected in cases:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(
                    units.celsius_to_kelvin(t_c), expected, places=9)


class FahrenheitChangeTest(unittest.TestCase):
    def test_changes_scale_without_offset(self):
        # A change in temperature has no 32 degree offset.
        cases = [(0.0, 0.0), (1.8, 1.0), (18.0, 10.0), (-9.0, -5.0),
                 (32.0, 160.0 / 9.0), (212, 1060.0 / 9.0)]
        for delta_f, expected in cases:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), expected,
                    places=9)


class PpmToMgPerM3Test(unittest.TestCase):
    # Ideal gas law: ppm * g/mol * kPa / (J/(mol K) * K) gives mg/m3.
    R = 8.314462618
    # Loose enough to accept rounded constants such as 24.45 L/mol.
    REL = 5e-4

    def expected(self, ppm, molar_mass, t_c=25.0, p_kpa=101.325):
        return ppm * molar_mass * p_kpa / (self.R * (t_c + 273.15))

    def check(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, rel_tol=self.REL),
                        f"{actual!r} != {expected!r}")

    def test_defaults(self):
        # CO at 25 degC and 1 atm: 28.01 g/mol / 24.465 L/mol
        self.check(units.ppm_to_mg_per_m3(1.0, 28.01), 1.1449)

    def test_temperature(self):
        for t_c in (-30.0, 0.0, 40.0, 200.0):
            with self.subTest(t_c=t_c):
                self.check(units.ppm_to_mg_per_m3(10.0, 46.0055, t_c=t_c),
                           self.expected(10.0, 46.0055, t_c=t_c))

    def test_pressure(self):
        for p_kpa in (50.0, 80.0, 200.0):
            with self.subTest(p_kpa=p_kpa):
                self.check(units.ppm_to_mg_per_m3(10.0, 64.066, p_kpa=p_kpa),
                           self.expected(10.0, 64.066, p_kpa=p_kpa))

    def test_positional_order(self):
        self.check(units.ppm_to_mg_per_m3(5.0, 48.0, 10.0, 90.0),
                   self.expected(5.0, 48.0, 10.0, 90.0))

    def test_zero_ppm(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 28.01), 0.0)


class WindComponentsTest(unittest.TestCase):
    def check(self, speed, direction, u, v):
        actual_u, actual_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(actual_u, u, places=9)
        self.assertAlmostEqual(actual_v, v, places=9)

    def test_cardinal_directions(self):
        # The wind blows toward the side opposite to direction_deg.
        cases = [(0, 0, -10), (90, -10, 0), (180, 0, 10), (270, 10, 0),
                 (360, 0, -10)]
        for direction, u, v in cases:
            with self.subTest(direction=direction):
                self.check(10.0, direction, u, v)

    def test_oblique_directions(self):
        # u and v differ in size at these angles, so a swap is detected.
        h = 5.0 * math.sqrt(3.0)
        cases = [(30, -5, -h), (120, -h, 5), (210, 5, h), (300, h, -5)]
        for direction, u, v in cases:
            with self.subTest(direction=direction):
                self.check(10.0, direction, u, v)

    def test_calm(self):
        self.check(0.0, 137.0, 0.0, 0.0)


class ActivityAfterTest(unittest.TestCase):
    def check(self, args, expected):
        actual = units.activity_after(*args)
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-9),
                        f"{actual!r} != {expected!r}")

    def test_no_time_elapsed(self):
        self.check((500.0, 6.0, 0.0), 500.0)

    def test_whole_half_lives(self):
        self.check((800.0, 6.0, 360.0), 400.0)
        self.check((800.0, 6.0, 1080.0), 100.0)

    def test_fraction_of_half_life(self):
        self.check((800.0, 2.0, 60.0), 800.0 / math.sqrt(2.0))

    def test_short_half_life(self):
        self.check((1000.0, 0.5, 60.0), 250.0)

    def test_zero_activity(self):
        self.check((0.0, 6.0, 90.0), 0.0)


if __name__ == "__main__":
    unittest.main()
