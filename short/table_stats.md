# table_stats.py

A missing value is `None`.

- `column_means(table)`: give the mean of each column of a table. The table is
  a list of rows.
- `sample_variance(values)`: give the sample variance.
- `standard_error(values)`: give the standard error of the mean.
- `welch_t(a, b)`: give `(t, df)`, the t value and the degrees of freedom of
  Welch's t test for two samples.
- `pearson(x, y)`: give the Pearson correlation of two columns.
