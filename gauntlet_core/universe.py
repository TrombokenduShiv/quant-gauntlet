"""Point-in-time universe, following PREREG.md."""

import datetime as dt

import polars as pl

MONTHS = pl.date_range(dt.date(2020, 1, 1), dt.date(2024, 12, 1), "1mo", eager=True)


def clean_bars(panel, excluded):
    """Keep valid bars of allowed assets. A dropped bar counts as missing."""
    base = pl.col("symbol").str.strip_suffix("USDT")
    valid = (
        pl.col("close").is_finite()
        & (pl.col("close") > 0)
        & pl.col("quote_volume").is_finite()
        & (pl.col("quote_volume") > 0)
    )
    return panel.filter(valid & ~base.is_in(list(excluded)))


def assign_asset_ids(bars):
    """More than 7 missing days in a row starts a new asset ID."""
    step = pl.col("day").diff().over("symbol").dt.total_days()
    part = (step > 8).fill_null(False).cast(pl.Int32).cum_sum().over("symbol")
    return (
        bars.sort("symbol", "day")
        .with_columns(asset=pl.format("{}#{}", "symbol", part))
    )


def monthly_members(bars, months=MONTHS, top=50, min_bars=90):
    """Members of month M use only bars dated before M."""
    picks = []
    for month in months:
        past = bars.filter(pl.col("day") < month)
        recent = pl.col("day") >= month - dt.timedelta(30)
        ranked = (
            past.group_by("asset")
            .agg(
                bars=pl.len(),
                volume=pl.col("quote_volume").filter(recent).sum(),
            )
            .filter((pl.col("bars") >= min_bars) & (pl.col("volume") > 0))
            .sort(["volume", "asset"], descending=[True, False])
            .head(top)
        )
        picks.append(ranked.select(month=pl.lit(month), asset="asset"))
    return pl.concat(picks)
