import numpy as np
import pytest

from gauntlet_core.bootstrap import bootstrap_ci, stationary_indices
from gauntlet_core.features import features
from gauntlet_core.registry import logged_run
from gauntlet_core.shuffle import shuffle_keeping_market, shuffle_within
from gauntlet_core.stats import per_date_spearman


def test_windows_do_not_overlap():
    returns = np.arange(1.0, 7.0).reshape(-1, 1)
    out = features(returns, h=2)
    assert out["past_ret"][2, 0] == 2 + 3
    assert out["future_ret"][2, 0] == 4 + 5
    assert np.isnan(out["future_ret"][4, 0])


def test_missing_day_drops_the_window():
    returns = np.array([[1.0], [np.nan], [3.0], [4.0]])
    assert np.isnan(features(returns, h=2)["past_ret"][2, 0])


def test_future_change_cannot_move_past_features():
    a = np.random.default_rng(0).normal(size=(20, 3))
    b = a.copy()
    b[11:] = 9.0
    assert np.array_equal(
        features(a, 5)["past_var"][:11], features(b, 5)["past_var"][:11],
        equal_nan=True,
    )


def test_per_date_needs_enough_coins():
    x = np.arange(12.0).reshape(1, -1)
    member = np.ones_like(x, dtype=bool)
    assert per_date_spearman(x, x, member)[0] == pytest.approx(1.0)
    member[0, :3] = False
    assert np.isnan(per_date_spearman(x, x, member)[0])


def test_shuffle_keeps_values_and_holes():
    x = np.random.default_rng(1).normal(size=(50, 2))
    x[3, 0] = np.nan
    y = shuffle_within(x, np.random.default_rng(2))
    assert np.array_equal(np.isnan(x), np.isnan(y))
    assert np.allclose(np.sort(x, axis=0), np.sort(y, axis=0), equal_nan=True)
    assert not np.allclose(x, y, equal_nan=True)


def test_shared_crash_stays_on_its_date():
    x = np.full((30, 3), 0.01)
    x[7] = -0.4
    y = shuffle_keeping_market(x, np.random.default_rng(3))
    assert np.allclose(x, y)
    assert not np.allclose(x, shuffle_within(x, np.random.default_rng(3)))


def test_bootstrap_blocks_and_repeatability():
    idx = stationary_indices(1000, 30, np.random.default_rng(4))
    assert idx.min() >= 0 and idx.max() < 1000
    assert np.mean(np.diff(idx) % 1000 == 1) > 0.9
    data = np.random.default_rng(5).normal(1.0, 1.0, size=(500, 1))
    first = bootstrap_ci(data, lambda m: m[0], 30, n_boot=200)
    assert first == bootstrap_ci(data, lambda m: m[0], 30, n_boot=200)
    assert first[1] < first[0] < first[2]


def test_crash_is_logged(tmp_path):
    log = tmp_path / "trials.md"
    with pytest.raises(KeyError), logged_run("x", {}, log=log):
        raise KeyError("boom")
    assert "crash: KeyError" in log.read_text("utf-8")
