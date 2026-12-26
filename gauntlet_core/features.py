"""Returns and past/future windows on a (day, asset) grid."""

import datetime as dt

import numpy as np

START = dt.date(2019, 1, 1)
END = dt.date(2024, 12, 31)


def return_matrix(bars, start=START, end=END):
    """Log returns. NaN unless both day t and day t-1 have a bar."""
    days = np.arange(start, end + dt.timedelta(1), dtype="datetime64[D]")
    assets = sorted(bars["asset"].unique())
    column = {name: j for j, name in enumerate(assets)}
    close = np.full((len(days), len(assets)), np.nan)
    rows = (bars["day"].to_numpy().astype("datetime64[D]") - days[0]).astype(int)
    cols = np.array([column[a] for a in bars["asset"]])
    if (rows < 0).any() or (rows >= len(days)).any():
        raise ValueError("bar outside the calendar")
    if len(set(zip(rows, cols, strict=True))) != len(rows):
        raise ValueError("duplicate asset day")
    close[rows, cols] = bars["close"].to_numpy()
    returns = np.full_like(close, np.nan)
    returns[1:] = np.log(close[1:] / close[:-1])
    return days, assets, returns


def member_matrix(members, days, assets):
    column = {name: j for j, name in enumerate(assets)}
    month_of_day = days.astype("datetime64[M]")
    mask = np.zeros((len(days), len(assets)), dtype=bool)
    for month, asset in members.select("month", "asset").iter_rows():
        mask[month_of_day == np.datetime64(month, "M"), column[asset]] = True
    return mask


def window_sum(x, h, first):
    """Sum of x[t+first : t+first+h]. NaN if any value is missing."""
    good = np.isfinite(x)
    zero = np.zeros((1, x.shape[1]))
    total = np.vstack([zero, np.cumsum(np.where(good, x, 0.0), axis=0)])
    count = np.vstack([zero, np.cumsum(good, axis=0)])
    out = np.full(x.shape, np.nan)
    for t in range(len(x)):
        a, b = t + first, t + first + h
        if a >= 0 and b <= len(x):
            full = count[b] - count[a] == h
            out[t, full] = (total[b] - total[a])[full]
    return out


def features(returns, h, gap=0):
    """Past window ends at t. Future window starts at t+1+gap."""
    square = returns**2
    return {
        "past_var": window_sum(square, h, 1 - h),
        "future_var": window_sum(square, h, 1 + gap),
        "past_ret": window_sum(returns, h, 1 - h),
        "future_ret": window_sum(returns, h, 1 + gap),
    }


def date_mask(days, h, gap=0):
    """Dates t whose future window ends by 2024-12-31."""
    last = np.datetime64(END) - np.timedelta64(h + gap, "D")
    return (days >= np.datetime64("2020-01-01")) & (days <= last)
