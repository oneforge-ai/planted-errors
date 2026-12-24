"""Unit tests for integrate.py.

Behaviour is taken from DESCRIPTION.md:

- trapezoid(x, y): integrate y over x with the trapezoid rule.
- mean_between(x, y, start, end): mean of the curve y(x) between start and end.
- "A missing y is None."

Assumptions (DESCRIPTION.md does not state these explicitly):

- Trapezoid sum: sum over i of (x[i+1] - x[i]) * (y[i] + y[i+1]) / 2.
- mean_between = integral from start to end divided by (end - start).
  Tests only use grids whose points include start and end, so no
  interpolation is needed at the boundaries.
- "A missing y is None" is read as: passing y=None returns None.
  Those tests are in a separate class so they are easy to drop or change
  if the intended meaning differs.
"""

import unittest

import integrate


PLACES = 9


class TestTrapezoid(unittest.TestCase):

    def test_single_interval(self):
        # Area of a trapezoid with parallel sides 2 and 4, width 1 -> 3.
        self.assertAlmostEqual(integrate.trapezoid([0, 1], [2, 4]), 3.0, places=PLACES)

    def test_constant_function(self):
        x = [0, 1, 2, 3, 4]
        y = [5, 5, 5, 5, 5]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 20.0, places=PLACES)

    def test_linear_function_is_exact(self):
        # Integral of y = x from 0 to 1 is 0.5; trapezoid is exact for linear y.
        x = [0, 0.25, 0.5, 0.75, 1.0]
        y = list(x)
        self.assertAlmostEqual(integrate.trapezoid(x, y), 0.5, places=PLACES)

    def test_quadratic_known_value(self):
        # Samples of y = x^2 at x = 0, 1, 2. Exact value of the trapezoid sum:
        # (1-0)*(0+1)/2 + (2-1)*(1+4)/2 = 0.5 + 2.5 = 3.0
        # (The true integral 8/3 differs, so this checks the rule, not the limit.)
        x = [0, 1, 2]
        y = [0, 1, 4]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 3.0, places=PLACES)

    def test_non_uniform_spacing(self):
        x = [0, 1, 3, 6]
        y = [1, 1, 1, 1]
        # Constant y: area equals the length of the x range, 6.
        self.assertAlmostEqual(integrate.trapezoid(x, y), 6.0, places=PLACES)

    def test_negative_values_cancel(self):
        # Symmetric curve about the x-axis integrates to zero.
        x = [-1, 0, 1]
        y = [-1, 0, 1]
        self.assertAlmostEqual(integrate.trapezoid(x, y), 0.0, places=PLACES)

    def test_negative_area(self):
        x = [0, 1]
        y = [-2, -4]
        self.assertAlmostEqual(integrate.trapezoid(x, y), -3.0, places=PLACES)

    def test_reversed_x_gives_negated_area(self):
        x = [0, 1, 2]
        y = [0, 1, 4]
        forward = integrate.trapezoid(x, y)
        backward = integrate.trapezoid(list(reversed(x)), list(reversed(y)))
        self.assertAlmostEqual(backward, -forward, places=PLACES)

    def test_accepts_tuples(self):
        self.assertAlmostEqual(
            integrate.trapezoid((0, 1, 2), (0, 1, 4)), 3.0, places=PLACES
        )

    def test_returns_number(self):
        result = integrate.trapezoid([0, 1], [1, 1])
        self.assertIsInstance(result, (int, float))


class TestMeanBetween(unittest.TestCase):

    def test_constant_function(self):
        x = [0, 1, 2, 3, 4]
        y = [7, 7, 7, 7, 7]
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 7.0, places=PLACES)

    def test_linear_full_range(self):
        # Mean of y = x over [0, 4] is 2.
        x = [0, 1, 2, 3, 4]
        y = list(x)
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 4), 2.0, places=PLACES)

    def test_linear_subrange(self):
        # Mean of y = x over [1, 3] is 2.
        x = [0, 1, 2, 3, 4]
        y = list(x)
        self.assertAlmostEqual(integrate.mean_between(x, y, 1, 3), 2.0, places=PLACES)

    def test_subrange_of_quadratic_known_value(self):
        # Mean of y = x^2 over [0, 2] is (8/3)/2 = 4/3.
        # Grid is fine enough that trapezoid error is small.
        n = 200
        x = [2.0 * i / n for i in range(n + 1)]
        y = [v * v for v in x]
        self.assertAlmostEqual(
            integrate.mean_between(x, y, 0.0, 2.0), 4.0 / 3.0, places=4
        )

    def test_negative_mean(self):
        x = [0, 1, 2]
        y = [-1, -1, -1]
        self.assertAlmostEqual(integrate.mean_between(x, y, 0, 2), -1.0, places=PLACES)

    def test_mean_equals_trapezoid_divided_by_width(self):
        x = [0, 1, 2, 3, 4]
        y = [1, 3, 2, 5, 4]
        # Restrict to the points inside [1, 3] so the sub-integral is exact.
        sub_x = x[1:4]
        sub_y = y[1:4]
        expected = integrate.trapezoid(sub_x, sub_y) / (3 - 1)
        self.assertAlmostEqual(
            integrate.mean_between(x, y, 1, 3), expected, places=PLACES
        )

    def test_returns_number(self):
        result = integrate.mean_between([0, 1, 2], [1, 2, 3], 0, 2)
        self.assertIsInstance(result, (int, float))


class TestMissingY(unittest.TestCase):
    """Interpretation of 'A missing y is None': y=None returns None."""

    def test_trapezoid_none_y(self):
        self.assertIsNone(integrate.trapezoid([0, 1, 2], None))

    def test_mean_between_none_y(self):
        self.assertIsNone(integrate.mean_between([0, 1, 2], None, 0, 2))


if __name__ == "__main__":
    unittest.main()
