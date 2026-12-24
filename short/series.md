# series.py

- `moving_average(values, window)`: give the centred moving average of a
  series. The window is a number of points.
- `circular_mean(angles_deg)`: give the mean direction of angles in degrees.
- `half_life(times, counts)`: fit an exponential decay to the counts, and give
  its half-life in the unit of `times`.
- `autocorrelation(values, lag)`: give the autocorrelation of a series at a
  lag. The lag is a number of points.
