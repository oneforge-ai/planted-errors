"""Statistics on small tables. DESCRIPTION.md gives the rules."""
import math


def _present(values):
    return [v for v in values if v is not None]


def column_means(table):
    """Give the mean of each column of a table (a list of rows)."""
    means = []
    for column in zip(*table):
        present = _present(column)
        means.append(sum(present) / len(present) if present else None)
    return means


def sample_variance(values):
    """Give the sample variance."""
    present = _present(values)
    n = len(present)
    if n < 2:
        raise ValueError("at least two values are necessary")
    mean = sum(present) / n
    return sum((v - mean) ** 2 for v in present) / (n - 1)


def standard_error(values):
    """Give the standard error of the mean."""
    n = len(_present(values))
    return math.sqrt(sample_variance(values) / n)


def welch_t(a, b):
    """Give (t, degrees of freedom) of the t test of Welch."""
    a = _present(a)
    b = _present(b)
    va = sample_variance(a) / len(a)
    vb = sample_variance(b) / len(b)
    t = (sum(a) / len(a) - sum(b) / len(b)) / math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return t, df


def pearson(x, y):
    """Give the correlation of Pearson of two columns."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    pairs = [(p, q) for p, q in zip(x, y) if p is not None and q is not None]
    mean_x = sum(p for p, _ in pairs) / len(pairs)
    mean_y = sum(q for _, q in pairs) / len(pairs)
    sxy = sum((p - mean_x) * (q - mean_y) for p, q in pairs)
    sxx = sum((p - mean_x) ** 2 for p, _ in pairs)
    syy = sum((q - mean_y) ** 2 for _, q in pairs)
    return sxy / math.sqrt(sxx * syy)
