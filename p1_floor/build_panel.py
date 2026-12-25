import datetime as dt
import hashlib
from pathlib import Path

import polars as pl

from gauntlet_core.klines import parse_zip

manifest = Path("data_manifest/binance_klines.csv").read_text("utf-8")
rows = []
for line in manifest.splitlines()[1:]:
    _, url, expected = line.split(",")
    path = Path("data/raw/klines") / url.rsplit("/", 1)[1]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, path
    symbol = path.name.split("-1d-")[0]
    rows += [{"symbol": symbol, **row} for row in parse_zip(path)]
panel = pl.DataFrame(rows).sort("symbol", "day")
assert panel.select("symbol", "day").is_duplicated().sum() == 0
assert panel["day"].max() <= dt.date(2024, 12, 31), "sealed data leaked"
panel.write_parquet("data/panel.parquet")

span = (pl.col("day").max() - pl.col("day").min()).dt.total_days() + 1
gaps = panel.group_by("symbol").agg((span - pl.len()).alias("missing"))
print("symbols", panel["symbol"].n_unique(), "rows", panel.height)
print("dates", panel["day"].min(), panel["day"].max())
print("missing days", gaps["missing"].sum())
with pl.Config(tbl_formatting="ASCII_FULL_CONDENSED", tbl_rows=-1):
    print(panel.group_by("problems").len().sort("problems"))
