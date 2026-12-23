"""Teaching demo: three coins, two dates. Not evidence of anything."""

import datetime as dt
import hashlib
import io
import math
import zipfile
from pathlib import Path

import requests
from scipy.stats import spearmanr

BASE = "https://data.binance.vision/data/spot/monthly/klines"
COINS = ["BTCUSDT", "ETHUSDT", "DOGEUSDT"]
MONTHS = ["2020-01", "2020-02", "2020-03"]
DATES = [dt.date(2020, 2, 1), dt.date(2020, 3, 11)]
H = 5


def fetch(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.content


def load_closes(coin):
    closes = {}
    for month in MONTHS:
        name = f"{coin}-1d-{month}.zip"
        url = f"{BASE}/{coin}/1d/{name}"
        blob = fetch(url)
        digest = hashlib.sha256(blob).hexdigest()
        if digest != fetch(url + ".CHECKSUM").decode().split()[0]:
            raise ValueError(f"checksum mismatch: {name}")
        with open("data_manifest/binance.csv", "a") as log:
            log.write(f"{dt.date.today()},{url},{digest}\n")
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            text = archive.read(archive.namelist()[0]).decode()
        for row in (line.split(",") for line in text.splitlines()):
            stamp = int(row[0])
            if stamp >= 10**14:  # microseconds to milliseconds
                stamp //= 1000
            day = dt.datetime.fromtimestamp(stamp / 1000, dt.UTC).date()
            closes[day] = float(row[4])
    return closes


def realised_variance(closes, t, first, last):
    total = 0.0
    for offset in range(first, last + 1):
        day = t + dt.timedelta(offset)
        previous = day - dt.timedelta(1)
        total += math.log(closes[day] / closes[previous]) ** 2
    return total


Path("data_manifest").mkdir(exist_ok=True)
data = {coin: load_closes(coin) for coin in COINS}
all_past, all_future, daily = [], [], []

for t in DATES:
    past = [realised_variance(data[c], t, 1 - H, 0) for c in COINS]
    future = [realised_variance(data[c], t, 1, H) for c in COINS]
    print(f"\n{t}")
    for coin, p, f in zip(COINS, past, future):
        print(f"  {coin:9s} past={p:.5f} future={f:.5f}")
    rho = spearmanr(past, future).statistic
    print(f"  per-date correlation: {rho:+.2f}")
    daily.append(rho)
    all_past += past
    all_future += future

print(f"\nAverage per-date: {sum(daily) / len(daily):+.2f}")
print(f"Pooled: {spearmanr(all_past, all_future).statistic:+.2f}")
print("Data: Binance (CC BY-NC-SA 4.0). Demo only.")
