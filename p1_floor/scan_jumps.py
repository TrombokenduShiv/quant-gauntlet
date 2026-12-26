"""List price jumps of 3x or more that could be splits, not trading."""

import math

import polars as pl

bars = pl.read_parquet("data/bars.parquet").sort("asset", "day")
jumps = bars.with_columns(
    days=pl.col("day").diff().over("asset").dt.total_days(),
    ratio=(pl.col("close") / pl.col("close").shift(1)).over("asset"),
).filter(pl.col("ratio").log().abs() > math.log(3))

with pl.Config(tbl_formatting="ASCII_FULL_CONDENSED", tbl_rows=-1):
    print(jumps.select("asset", "day", "days", "ratio"))
