"""Within-asset shuffles. Missing days stay where they were."""

import numpy as np


def shuffle_within(returns, rng):
    out = returns.copy()
    for j in range(returns.shape[1]):
        keep = np.flatnonzero(np.isfinite(returns[:, j]))
        out[keep, j] = rng.permutation(returns[keep, j])
    return out


def shuffle_keeping_market(returns, rng):
    """Shuffle each asset's return minus the day's median, then add it back."""
    market = np.zeros(len(returns))
    days = np.isfinite(returns).any(axis=1)
    market[days] = np.nanmedian(returns[days], axis=1)
    return shuffle_within(returns - market[:, None], rng) + market[:, None]
