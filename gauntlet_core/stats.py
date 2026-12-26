"""Rank correlations."""

import numpy as np
from scipy.stats import rankdata


def spearman(x, y):
    if len(x) < 2:
        return np.nan
    a, b = rankdata(x), rankdata(y)
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def per_date_spearman(x, y, member, min_coins=10):
    """One correlation per day. NaN when fewer than min_coins are usable."""
    use = member & np.isfinite(x) & np.isfinite(y)
    out = np.full(len(x), np.nan)
    for t in np.flatnonzero(use.sum(axis=1) >= min_coins):
        out[t] = spearman(x[t, use[t]], y[t, use[t]])
    return out


def pooled_spearman(x, y, member):
    use = member & np.isfinite(x) & np.isfinite(y)
    return spearman(x[use], y[use])
