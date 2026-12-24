from pathlib import Path

names = Path("data_manifest/symbols_usdt.txt").read_text(encoding="utf-8").split()
bases = {n.removesuffix("USDT") for n in names}
fixed = {
    "stable": "USDC BUSD TUSD USDP PAX DAI FDUSD UST USTC USDS USDSB SUSD USDD XUSD AEUR EURI",
    "fiat": "EUR GBP AUD",
    "gold": "PAXG",
    "wrapped": "WBTC WBETH BETH BNSOL",
}
rows = {b: c for c, group in fixed.items() for b in group.split() if b in bases}
for base in bases:
    if base in ("BULL", "BEAR"):
        rows[base] = "leveraged"
    for end in ("UP", "DOWN", "BULL", "BEAR"):
        if base.endswith(end) and base.removesuffix(end) in bases:
            rows[base] = "leveraged"
lines = [f"{b},{rows[b]},by design" for b in sorted(rows)]
Path("p1_floor/excluded_bases.csv").write_text(
    "\n".join(["base,class,reason", *lines]), encoding="utf-8"
)
print("\n".join(lines))
