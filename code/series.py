"""Tools for series of measurements. DESCRIPTION.md gives the rules."""
import math


def moving_average(values, window):
    """Give the centred moving average."""
    if window < 1 or window % 2 == 0:
        raise ValueError("window must be odd and positive")
    half = window // 2
    result = []
    for i in range(len(values)):
        first = i - half
        last = i + half
        if first < 0 or last >= len(values):
            result.append(None)
        else:
            result.append(sum(values[first:last + 1]) / window)
    return result


def circular_mean(angles_deg):
    """Give the mean direction of angles in degrees."""
    s = sum(math.sin(math.radians(a)) for a in angles_deg)
    c = sum(math.cos(math.radians(a)) for a in angles_deg)
    angle = math.degrees(math.atan2(s, c)) % 360.0
    # a very small negative angle is rounded up to 360 by the modulo
    return 0.0 if angle == 360.0 else angle


def half_life(times, counts):
    """Fit an exponential decay and give its half-life."""
    logs = [math.log(c) for c in counts]
    n = len(times)
    mean_t = sum(times) / n
    mean_l = sum(logs) / n
    slope = (sum((t - mean_t) * (v - mean_l) for t, v in zip(times, logs))
             / sum((t - mean_t) ** 2 for t in times))
    return -math.log(2.0) / slope


def autocorrelation(values, lag):
    """Give the autocorrelation at a lag."""
    n = len(values)
    if not 0 <= lag < n:
        raise ValueError("lag must be from 0 to n - 1")
    mean = sum(values) / n
    top = sum((values[i] - mean) * (values[i + lag] - mean) for i in range(n - lag))
    bottom = sum((v - mean) ** 2 for v in values)
    return top / bottom
