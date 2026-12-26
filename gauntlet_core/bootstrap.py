"""Circular stationary bootstrap over dates (Politis and Romano, 1994)."""

import numpy as np

SEED = 20261223


def mean_block(h):
    return max(30, 2 * h)


def stationary_indices(n, block, rng):
    new = rng.random(n) < 1 / block
    new[0] = True
    begin = np.flatnonzero(new)
    which = np.cumsum(new) - 1
    start = rng.integers(0, n, size=len(begin))
    return (start[which] + np.arange(n) - begin[which]) % n


def bootstrap_ci(columns, statistic, block, n_boot=2000, seed=SEED):
    """95% percentile interval of statistic(column means).

    columns has one row per date. All columns are resampled together.
    Returns (estimate, low, high).
    """
    data = np.array(columns, dtype=float)
    whole = np.isfinite(data).all(axis=1)
    if not whole.any():
        raise ValueError("no usable dates")
    # Trim the ends only: interior holes keep their place in the calendar.
    data[~whole] = np.nan
    first, last = np.flatnonzero(whole)[[0, -1]]
    data = data[first : last + 1]
    rng = np.random.default_rng(seed)
    draws = [
        statistic(np.nanmean(data[stationary_indices(len(data), block, rng)], axis=0))
        for _ in range(n_boot)
    ]
    low, high = np.percentile(draws, [2.5, 97.5])
    return float(statistic(np.nanmean(data, axis=0))), float(low), float(high)


def p1_interval(rho_var, rho_dir, block, n_boot=2000, seed=SEED):
    """Interval for mean(var) - abs(mean(dir)) = min(var - dir, var + dir)."""
    columns = np.column_stack([rho_var, rho_dir])
    minus = bootstrap_ci(columns, lambda m: m[0] - m[1], block, n_boot, seed)
    plus = bootstrap_ci(columns, lambda m: m[0] + m[1], block, n_boot, seed)
    return tuple(min(a, b) for a, b in zip(minus, plus, strict=True))
