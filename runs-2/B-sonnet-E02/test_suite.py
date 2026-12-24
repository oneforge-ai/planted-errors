"""Tests for units.py, written from DESCRIPTION.md.

Expected values come from the physical definitions, not from the module.
Behaviour that the description does not specify (invalid input, exact return
types) is not tested.
"""
import math
import unittest

import units

# Allows for rounded physical constants (for example R = 8.314, or a molar
# volume of 24.45 L/mol), but not for using the wrong temperature or pressure.
PPM_REL_TOL = 1e-3


class CelsiusToKelvinTest(unittest.TestCase):
    def test_known_points(self):
        for t_c, expected in [(0.0, 273.15), (100.0, 373.15), (25.0, 298.15),
                              (-40.0, 233.15), (-273.15, 0.0)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), expected,
                                       places=9)


class FahrenheitChangeTest(unittest.TestCase):
    def test_changes_have_no_32_degree_offset(self):
        for delta_f, expected in [(0.0, 0.0), (1.8, 1.0), (9.0, 5.0),
                                  (180.0, 100.0), (-18.0, -10.0),
                                  (32.0, 160.0 / 9.0)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), expected,
                    places=9)


class PpmToMgPerM3Test(unittest.TestCase):
    def assertConc(self, actual, expected):
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=PPM_REL_TOL, abs_tol=1e-12),
            f"{actual!r} is not close to {expected!r}")

    @staticmethod
    def expected(ppm, molar_mass, t_c, p_kpa):
        # Ideal gas: litres per mole = R T / P, with P in kPa.
        return ppm * molar_mass * p_kpa / (8.314462618 * (t_c + 273.15))

    def test_defaults_are_25_c_and_one_atmosphere(self):
        # CO, molar volume 24.465 L/mol
        self.assertConc(units.ppm_to_mg_per_m3(1.0, 28.01), 28.01 / 24.465)

    def test_standard_temperature_and_pressure(self):
        self.assertConc(
            units.ppm_to_mg_per_m3(10.0, 44.01, t_c=0.0, p_kpa=101.325),
            10.0 * 44.01 / 22.414)

    def test_temperature_and_pressure_are_used(self):
        for t_c, p_kpa in [(-20.0, 101.325), (40.0, 101.325), (25.0, 80.0),
                           (25.0, 200.0), (5.0, 70.0)]:
            with self.subTest(t_c=t_c, p_kpa=p_kpa):
                self.assertConc(
                    units.ppm_to_mg_per_m3(50.0, 64.07, t_c, p_kpa),
                    self.expected(50.0, 64.07, t_c, p_kpa))

    def test_zero_mixing_ratio(self):
        self.assertConc(units.ppm_to_mg_per_m3(0.0, 48.0), 0.0)


class WindComponentsTest(unittest.TestCase):
    def assertWind(self, speed, direction, u, v):
        actual_u, actual_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(actual_u, u, places=7)
        self.assertAlmostEqual(actual_v, v, places=7)

    def test_cardinal_directions(self):
        # The direction is where the wind comes FROM.
        for direction, u, v in [(0, 0, -10), (90, -10, 0),
                                (180, 0, 10), (270, 10, 0), (360, 0, -10)]:
            with self.subTest(direction=direction):
                self.assertWind(10.0, direction, u, v)

    def test_oblique_directions(self):
        # 30 degrees tells sine apart from cosine.
        h = 5.0 * math.sqrt(3.0)
        for direction, u, v in [(30, -5, -h), (120, -h, 5),
                                (210, 5, h), (300, h, -5)]:
            with self.subTest(direction=direction):
                self.assertWind(10.0, direction, u, v)

    def test_calm(self):
        self.assertWind(0.0, 137.0, 0.0, 0.0)


class ActivityAfterTest(unittest.TestCase):
    def assertActivity(self, args, expected):
        actual = units.activity_after(*args)
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-9),
                        f"{args}: {actual!r} is not close to {expected!r}")

    def test_no_time_elapsed(self):
        self.assertActivity((500.0, 6.0, 0.0), 500.0)

    def test_half_lives_with_minutes_and_hours(self):
        self.assertActivity((800.0, 6.0, 360.0), 400.0)
        self.assertActivity((800.0, 6.0, 1080.0), 100.0)
        self.assertActivity((800.0, 0.5, 30.0), 400.0)

    def test_fraction_of_a_half_life(self):
        self.assertActivity((1000.0, 2.0, 60.0), 1000.0 / math.sqrt(2.0))


if __name__ == "__main__":
    unittest.main()
