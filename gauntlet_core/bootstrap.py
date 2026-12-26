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
    data = np.asarray(columns, dtype=float)
    data = data[np.isfinite(data).all(axis=1)]
    if len(data) == 0:
        raise ValueError("no usable dates")
    rng = np.random.default_rng(seed)
    draws = [
        statistic(data[stationary_indices(len(data), block, rng)].mean(axis=0))
        for _ in range(n_boot)
    ]
    low, high = np.percentile(draws, [2.5, 97.5])
    return float(statistic(data.mean(axis=0))), float(low), float(high)
