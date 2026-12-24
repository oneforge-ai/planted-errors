"""Tests for units.py, written from DESCRIPTION.md."""

import math
import unittest

import units

# Molar gas constant, J/(mol K).
R = 8.314462618
# Allows rounded gas constants (e.g. 8.314), but not 273 in place of 273.15.
GAS_REL_TOL = 2e-4


def expected_mg_per_m3(ppm, molar_mass, t_c=25.0, p_kpa=101.325):
    """Ideal gas law: the molar volume in L/mol is R*T/p with p in kPa."""
    return ppm * molar_mass / (R * (t_c + 273.15) / p_kpa)


class CelsiusToKelvinTests(unittest.TestCase):
    def test_known_points(self):
        for t_c, kelvin in [(0.0, 273.15), (100.0, 373.15), (25.0, 298.15),
                            (-40.0, 233.15), (-273.15, 0.0)]:
            with self.subTest(t_c=t_c):
                self.assertAlmostEqual(units.celsius_to_kelvin(t_c), kelvin,
                                       places=9)


class FahrenheitChangeTests(unittest.TestCase):
    def test_change_has_no_32_degree_offset(self):
        for delta_f, delta_c in [(0.0, 0.0), (9.0, 5.0), (1.8, 1.0),
                                 (32.0, 160.0 / 9.0), (180.0, 100.0),
                                 (-18.0, -10.0)]:
            with self.subTest(delta_f=delta_f):
                self.assertAlmostEqual(
                    units.fahrenheit_change_to_celsius(delta_f), delta_c,
                    places=9)


class PpmToMgPerM3Tests(unittest.TestCase):
    def check(self, actual, expected):
        self.assertTrue(
            math.isclose(actual, expected, rel_tol=GAS_REL_TOL),
            f"got {actual!r}, expected about {expected!r}")

    def test_defaults(self):
        # CO at 25 degC and 1 atm: 1 ppm is about 1.145 mg/m3.
        self.check(units.ppm_to_mg_per_m3(1.0, 28.01),
                   expected_mg_per_m3(1.0, 28.01))

    def test_temperature(self):
        for t_c in (-30.0, 0.0, 40.0, 200.0):
            with self.subTest(t_c=t_c):
                self.check(units.ppm_to_mg_per_m3(10.0, 46.0055, t_c=t_c),
                           expected_mg_per_m3(10.0, 46.0055, t_c=t_c))

    def test_pressure_in_kpa(self):
        for p_kpa in (50.0, 80.0, 200.0):
            with self.subTest(p_kpa=p_kpa):
                self.check(units.ppm_to_mg_per_m3(10.0, 48.0, p_kpa=p_kpa),
                           expected_mg_per_m3(10.0, 48.0, p_kpa=p_kpa))

    def test_positional_argument_order(self):
        self.check(units.ppm_to_mg_per_m3(400.0, 44.01, 10.0, 90.0),
                   expected_mg_per_m3(400.0, 44.01, 10.0, 90.0))

    def test_zero_mixing_ratio(self):
        self.assertEqual(units.ppm_to_mg_per_m3(0.0, 44.01), 0.0)


class WindComponentsTests(unittest.TestCase):
    def check(self, speed, direction, u, v):
        actual_u, actual_v = units.wind_components(speed, direction)
        self.assertAlmostEqual(actual_u, u, places=9)
        self.assertAlmostEqual(actual_v, v, places=9)

    def test_cardinal_directions(self):
        # The direction is where the wind comes FROM.
        for direction, u, v in [(0.0, 0.0, -10.0), (90.0, -10.0, 0.0),
                                (180.0, 0.0, 10.0), (270.0, 10.0, 0.0),
                                (360.0, 0.0, -10.0)]:
            with self.subTest(direction=direction):
                self.check(10.0, direction, u, v)

    def test_oblique_direction(self):
        # From 30 degrees: distinguishes sine from cosine.
        self.check(10.0, 30.0, -5.0, -5.0 * math.sqrt(3.0))

    def test_calm(self):
        self.check(0.0, 123.0, 0.0, 0.0)


class ActivityAfterTests(unittest.TestCase):
    def check(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, rel_tol=1e-9),
                        f"got {actual!r}, expected {expected!r}")

    def test_no_elapsed_time(self):
        self.check(units.activity_after(500.0, 6.0, 0.0), 500.0)

    def test_whole_half_lives(self):
        # A half-life of 2 h is 120 min.
        for minutes, expected in [(120.0, 400.0), (240.0, 200.0),
                                  (360.0, 100.0)]:
            with self.subTest(minutes=minutes):
                self.check(units.activity_after(800.0, 2.0, minutes), expected)

    def test_fraction_of_half_life(self):
        self.check(units.activity_after(1000.0, 2.0, 60.0),
                   1000.0 / math.sqrt(2.0))


if __name__ == "__main__":
    unittest.main()
