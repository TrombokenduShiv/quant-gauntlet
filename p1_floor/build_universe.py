"""Build the monthly universe and check it cannot see the future."""

import datetime as dt
from pathlib import Path

import polars as pl

from gauntlet_core.registry import logged_run
from gauntlet_core.universe import (
    MONTHS,
    assign_asset_ids,
    clean_bars,
    monthly_members,
)

CONFIG = {"top": 50, "min_bars": 90, "max_gap": 7}

with logged_run("universe", CONFIG):
    panel = pl.read_parquet("data/panel.parquet")
    excluded = set(pl.read_csv("p1_floor/excluded_bases.csv")["base"])
    bars = assign_asset_ids(clean_bars(panel, excluded))
    members = monthly_members(bars)

    cut = dt.date(2022, 1, 1)
    early = MONTHS.filter(MONTHS <= cut)
    again = monthly_members(assign_asset_ids(
        clean_bars(panel.filter(pl.col("day") < cut), excluded)), early)
    assert again.equals(members.filter(pl.col("month") <= cut)), "future leak"

    bars.write_parquet("data/bars.parquet")
    members.write_parquet("data/universe.parquet")

    sizes = members.group_by("month").len()["len"]
    names = sorted(members["asset"].unique())
    print("months", sizes.len(), "members per month", sizes.min(), sizes.max())
    print("distinct assets ever selected", len(names))
    print("IDs created by relaunch gaps",
          bars.filter(~pl.col("asset").str.ends_with("#0"))["asset"].n_unique())
    print("future canary passed")
    Path("reports/universe_assets.txt").write_text("\n".join(names), "utf-8")
