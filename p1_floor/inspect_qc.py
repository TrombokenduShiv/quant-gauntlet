from pathlib import Path

import polars as pl

manifest = Path("data_manifest/binance_klines.csv").read_text(encoding="utf-8")
listed = {x.split(",")[1].rsplit("/", 1)[1] for x in manifest.splitlines()[1:]}
disk = {p.name for p in Path("data/raw/klines").glob("*.zip")}
print("manifest", len(listed), "disk", len(disk), "differ", len(listed ^ disk))

panel = pl.read_parquet("data/panel.parquet").sort("symbol", "day")
previous = pl.col("day").shift(1).over("symbol")
gap = ((pl.col("day") - previous).dt.total_days() - 1).alias("gap")
gaps = panel.with_columns(gap).filter(pl.col("gap") > 0)

with pl.Config(tbl_formatting="ASCII_FULL_CONDENSED", tbl_rows=-1, tbl_cols=-1):
    print(panel.filter(pl.col("problems") != ""))
    print(gaps.select("symbol", "day", "gap").sort("gap", descending=True).head(15))
print("gaps over 7 days:", gaps.filter(pl.col("gap") > 7).height)
