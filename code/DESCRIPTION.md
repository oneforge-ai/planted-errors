# What the code does

Four modules for the data of a small field study. A missing value in a column
or a curve is `None`.

## units.py

- `celsius_to_kelvin(t_c)`: a temperature in degrees Celsius to kelvin.
- `fahrenheit_change_to_celsius(delta_f)`: a temperature *difference* in
  degrees Fahrenheit to a difference in degrees Celsius.
- `ppm_to_mg_per_m3(ppm, molar_mass, t_c=25.0, p_kpa=101.325)`: a gas mixing
  ratio in ppm to a mass concentration in mg/m3, for an ideal gas. The molar
  mass is in g/mol, the temperature in degrees Celsius, and the pressure in
  kPa. The default state is 25 degrees Celsius and 101.325 kPa.
- `wind_components(speed, direction_deg)`: the pair `(u, v)` of a wind, with u
  positive to the east and v positive to the north. The direction is the one
  that the wind blows *from*, in degrees clockwise from north.
- `activity_after(activity_bq, half_life_h, elapsed_min)`: the activity of a
  radioactive sample after a time. The half-life is in hours. The elapsed time
  is in minutes.

## integrate.py

- `trapezoid(x, y)`: the integral of y over x with the trapezoid rule. The
  steps of x can be different from each other. A point with a missing y is
  dropped, and its two neighbours are joined by a straight line. If x
  decreases, the integral has the opposite sign.
- `mean_between(x, y, start, end)`: the mean of the piecewise linear curve
  between start and end. x increases. start and end can be between two points
  of the data; the curve is interpolated there. A start or an end outside of
  the data gives a `ValueError`.

## table_stats.py

A table is a list of rows. Missing values are ignored: they are not in a sum,
and they are not in a count.

- `column_means(table)`: a list with the mean of each column. A column with no
  value gives `None`.
- `sample_variance(values)`: the unbiased variance of a sample.
- `standard_error(values)`: the standard error of the mean of a sample.
- `welch_t(a, b)`: the pair `(t, df)` of the t test for two samples with
  unequal variances, with the degrees of freedom of Welch and Satterthwaite.
- `pearson(x, y)`: the correlation coefficient of two columns. A row counts
  only if both values are present.

## series.py

- `moving_average(values, window)`: the centred moving average. The window is
  an odd number of points. The result has the length of the input, and `None`
  where the window does not fit.
- `circular_mean(angles_deg)`: the mean direction of angles in degrees, from 0
  up to but not including 360.
- `half_life(times, counts)`: the half-life of an exponential decay, from a
  least-squares line through the natural logarithm of the counts. The result
  has the unit of `times`.
- `autocorrelation(values, lag)`: the sum of the products of the deviations at
  a distance of `lag`, divided by the sum of the squared deviations of the
  full series.
