import datetime as dt

import numpy as np
import polars as pl
import pytest

from gauntlet_core.bootstrap import p1_interval
from gauntlet_core.features import date_mask, return_matrix
from gauntlet_core.stats import pooled_spearman


def test_bar_before_calendar_is_refused():
    bars = pl.DataFrame({
        "asset": ["A"], "day": [dt.date(2018, 12, 31)], "close": [1.0],
    })
    with pytest.raises(ValueError):
        return_matrix(bars)


def test_gap_shortens_the_date_mask():
    days = np.arange("2024-12-01", "2025-01-01", dtype="datetime64[D]")
    assert days[date_mask(days, 5, gap=1)][-1] == np.datetime64("2024-12-25")


def test_empty_pool_is_nan():
    x = np.full((3, 2), np.nan)
    assert np.isnan(pooled_spearman(x, x, np.zeros((3, 2), dtype=bool)))


def test_p1_interval_covers_when_direction_is_zero():
    rng = np.random.default_rng(1)
    hits = 0
    for seed in range(100):
        var = 0.4 + 0.001 * rng.standard_normal(500)
        direction = 0.15 * rng.standard_normal(500)
        _, low, high = p1_interval(var, direction, 30, n_boot=200, seed=seed)
        hits += low <= 0.4 <= high
    assert hits >= 85
