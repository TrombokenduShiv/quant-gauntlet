import datetime as dt

import polars as pl

from gauntlet_core.universe import assign_asset_ids, clean_bars, monthly_members

MONTH = pl.Series([dt.date(2020, 1, 1)])


def bars(symbol, start, days, volume):
    return pl.DataFrame({
        "symbol": [symbol] * days,
        "day": [start + dt.timedelta(i) for i in range(days)],
        "close": [1.0] * days,
        "quote_volume": [volume] * days,
    })


def panel():
    start = dt.date(2019, 9, 1)
    return pl.concat([
        bars("AAAUSDT", start, 200, 5.0),
        bars("BBBUSDT", start, 200, 3.0),
        bars("NEWUSDT", dt.date(2019, 12, 1), 90, 99.0),
        bars("USDCUSDT", start, 200, 99.0),
    ])


def members(frame):
    return monthly_members(
        assign_asset_ids(clean_bars(frame, {"USDC"})), MONTH, top=2
    )["asset"].to_list()


def test_excluded_and_young_assets_stay_out():
    assert members(panel()) == ["AAAUSDT#0", "BBBUSDT#0"]


def test_future_rows_cannot_change_members():
    future = bars("BBBUSDT", dt.date(2020, 4, 1), 30, 1e9)
    assert members(pl.concat([panel(), future])) == members(panel())


def test_gap_of_more_than_7_days_is_a_new_asset():
    first = bars("AAAUSDT", dt.date(2020, 1, 1), 5, 1.0)
    for missing, expected in [(7, 1), (8, 2)]:
        later = bars("AAAUSDT", dt.date(2020, 1, 6 + missing), 5, 1.0)
        got = assign_asset_ids(pl.concat([first, later]))
        assert got["asset"].n_unique() == expected
