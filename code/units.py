"""Unit conversions for field data. DESCRIPTION.md gives the rules."""
import math

GAS_CONSTANT = 8.314462618  # J / (mol K)


def celsius_to_kelvin(t_c):
    """Convert a temperature from degrees Celsius to kelvin."""
    return t_c + 273.15


def fahrenheit_change_to_celsius(delta_f):
    """Convert a temperature difference from degrees Fahrenheit to Celsius."""
    return delta_f * 5.0 / 9.0


def ppm_to_mg_per_m3(ppm, molar_mass, t_c=25.0, p_kpa=101.325):
    """Convert a gas mixing ratio in ppm to a mass concentration in mg/m3."""
    # ppm * 1e-6 * (p_kpa * 1000) / (R T) * molar_mass * 1000: the powers cancel
    return ppm * molar_mass * p_kpa / (GAS_CONSTANT * celsius_to_kelvin(t_c))


def wind_components(speed, direction_deg):
    """Give (u, v) of a wind that blows from direction_deg."""
    angle = math.radians(direction_deg)
    u = -speed * math.sin(angle)
    v = -speed * math.cos(angle)
    return u, v


def activity_after(activity_bq, half_life_h, elapsed_min):
    """Give the activity of a sample after a time in minutes."""
    elapsed_h = elapsed_min / 60.0
    return activity_bq * 0.5 ** (elapsed_h / half_life_h)
