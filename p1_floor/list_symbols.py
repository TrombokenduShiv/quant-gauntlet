from pathlib import Path

from gauntlet_core.archive import list_s3

folders = list_s3("data/spot/monthly/klines/", "/")[1]
names = sorted(f.split("/")[-2] for f in folders)
usdt = [n for n in names if n.endswith("USDT")]
Path("data_manifest/symbols_usdt.txt").write_text("\n".join(usdt), encoding="utf-8")
print(len(usdt), "USDT pairs")
