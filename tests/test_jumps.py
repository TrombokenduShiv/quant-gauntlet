import datetime as dt

import numpy as np
import polars as pl

from gauntlet_core.features import return_matrix


def test_no_return_across_a_gap():
    days = [dt.date(2019, 1, 1), dt.date(2019, 1, 6)]
    bars = pl.DataFrame({"asset": ["A", "A"], "day": days, "close": [100.0, 1.0]})
    _, _, returns = return_matrix(bars, days[0], days[1])
    assert np.isnan(returns).all()
