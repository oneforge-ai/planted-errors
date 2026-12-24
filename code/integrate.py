"""Integrals of measured curves. DESCRIPTION.md gives the rules."""


def _present(x, y):
    """Drop each point whose y is missing."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    return [(xi, yi) for xi, yi in zip(x, y) if yi is not None]


def trapezoid(x, y):
    """Integrate y over x with the trapezoid rule."""
    points = _present(x, y)
    total = 0.0
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        step = x1 - x0
        total += step * (y0 + y1) / 2.0
    return total


def _value_at(points, x):
    """Interpolate linearly between the two neighbours of x."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError("x is outside of the data")


def mean_between(x, y, start, end):
    """Give the mean of the curve between start and end."""
    if not start < end:
        raise ValueError("start must be less than end")
    points = _present(x, y)
    inner = [p for p in points if start < p[0] < end]
    curve = [(start, _value_at(points, start))] + inner + [(end, _value_at(points, end))]
    area = trapezoid([p[0] for p in curve], [p[1] for p in curve])
    return area / (end - start)
