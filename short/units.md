# units.py

- `celsius_to_kelvin(t_c)`: convert a temperature from degrees Celsius to kelvin.
- `fahrenheit_change_to_celsius(delta_f)`: convert a temperature change in
  degrees Fahrenheit to a change in degrees Celsius.
- `ppm_to_mg_per_m3(ppm, molar_mass, t_c=25.0, p_kpa=101.325)`: convert a gas
  mixing ratio in ppm to a mass concentration in mg/m3. The molar mass is in
  g/mol, the temperature in degrees Celsius, and the pressure in kPa.
- `wind_components(speed, direction_deg)`: give the east and north components
  `(u, v)` of a wind. `direction_deg` is the direction that the wind blows
  from, in degrees.
- `activity_after(activity_bq, half_life_h, elapsed_min)`: give the activity
  in Bq of a radioactive sample after a time. The half-life is in hours, and
  the elapsed time is in minutes.
