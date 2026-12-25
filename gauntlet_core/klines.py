"""Parse Binance daily klines and flag bad rows."""

import datetime as dt
import math
import zipfile


def to_ms(stamp):
    """13 digits: keep. 16 digits: convert. Anything else: refuse."""
    if not isinstance(stamp, int) or stamp <= 0:
        raise ValueError(f"bad stamp: {stamp}")
    digits = len(str(stamp))
    if digits == 13:
        return stamp
    if digits == 16:
        return stamp // 1000
    raise ValueError(f"unknown time unit: {stamp}")


def qc_problems(row):
    o, h, low, c = row["open"], row["high"], row["low"], row["close"]
    if not all(map(math.isfinite, (o, h, low, c, row["quote_volume"]))):
        return ["nonfinite"]
    checks = {
        "price": min(o, h, low, c) <= 0,
        "high": h < max(o, c),
        "low": low > min(o, c),
        "volume": row["quote_volume"] <= 0,
    }
    return [name for name, bad in checks.items() if bad]


def parse_zip(path):
    with zipfile.ZipFile(path) as archive:
        (name,) = archive.namelist()
        text = archive.read(name).decode()
    rows = []
    for cells in (line.split(",") for line in text.splitlines()):
        if cells[0] == "open_time":
            continue
        ms = to_ms(int(cells[0]))
        if ms % 86_400_000:
            raise ValueError(f"not a daily row: {ms}")
        row = {
            "day": dt.datetime.fromtimestamp(ms / 1000, dt.UTC).date(),
            "open": float(cells[1]),
            "high": float(cells[2]),
            "low": float(cells[3]),
            "close": float(cells[4]),
            "quote_volume": float(cells[7]),
        }
        row["problems"] = ",".join(qc_problems(row))
        rows.append(row)
    return rows
