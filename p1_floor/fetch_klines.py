"""Download 1d klines, 2019-01 to 2024-12, and verify every file."""

import datetime as dt
import hashlib
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from gauntlet_core.archive import list_s3

FILES = "https://data.binance.vision/"
OUT = Path("data/raw/klines")


def keys_for(symbol):
    keys = list_s3(f"data/spot/monthly/klines/{symbol}/1d/")[0]
    return [
        k for k in keys
        if k.endswith(".zip") and "2019-01" <= k[-11:-4] <= "2024-12"
    ]


def get(url):
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    return response


def download(key):
    url = FILES + key
    path = OUT / key.rsplit("/", 1)[1]
    today = dt.datetime.now(dt.UTC).date()
    try:
        expected = get(url + ".CHECKSUM").text.split()[0]
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == expected:
            return f"{today},{url},{expected}", None
        blob = get(url).content
        if hashlib.sha256(blob).hexdigest() != expected:
            return None, f"checksum mismatch: {url}"
        path.write_bytes(blob)
        return f"{today},{url},{expected}", None
    except (requests.RequestException, IndexError) as error:
        return None, f"{url}: {error}"


OUT.mkdir(parents=True, exist_ok=True)
symbols = Path("data_manifest/symbols_usdt.txt").read_text("utf-8").split()
with ThreadPoolExecutor(8) as pool:
    found = list(pool.map(keys_for, symbols))
    keys = [k for group in found for k in group]
    assert keys, "no files found"
    print(len(keys), "files to verify")
    results = list(pool.map(download, keys))
empty = [s for s, group in zip(symbols, found, strict=True) if not group]
Path("data_manifest/symbols_no_files.txt").write_text("\n".join(empty), "utf-8")
errors = [error for _, error in results if error]
if errors:
    sys.exit("\n".join(errors))
lines = [line for line, _ in results]
Path("data_manifest/binance_klines.csv").write_text(
    "\n".join(["fetched,url,sha256", *lines]), "utf-8"
)
print(len(lines), "verified;", len(empty), "symbols had no files in the window")
