# quant-gauntlet

A preregistered test of LightWater's seven-phenomena protocol outside US equities, using Binance spot crypto data. This README is a study skeleton: **all study results are TODOs**; no empirical findings are reported here.

## Question

1. At the same horizon, is future variance easier to rank from past variance than future return is from past return?
2. Does coin-specific timing information fade between 20 and 90 days?

The protocol and decision rules were preregistered in [`PREREG.md`](PREREG.md).

## Data

- **Source:** Binance Vision spot USDT-pair daily candles, UTC.
- **Period:** data from 2019-01-01 is used for warm-up; evaluation dates run from 2020-01-01 through 2024-12-31, with each future window ending by 2024-12-31.
- **Monthly universe:** up to the top 50 eligible assets by quote volume over the previous 30 days, requiring at least 90 valid daily bars.
- **Exclusions and asset identity:** excluded base assets are listed in [`p1_floor/excluded_bases.csv`](p1_floor/excluded_bases.csv). A gap longer than 7 days starts a new asset ID.
- **Missing data:** a missing bar, zero volume, or missing close is treated as unavailable; a coin-date with a missing return in either analysis window is dropped. Drops will be counted. The preregistered delisting sensitivity retains unfinished windows with at least 3 days and scales variance by observed days.
- **Manifest and integrity:** [`data_manifest/`](data_manifest/) records the Binance files and checksums. Raw downloaded data are not included in this repository.

## Method

Daily log returns are `r_t = ln(close_t / close_(t-1))`. For horizon `h`, past returns cover `t-h+1` through `t`, and future returns cover `t+1` through `t+h`. Realised variance is the sum of squared returns; the horizon return is the sum of returns.

The primary statistic is the unweighted mean of date-level Spearman correlations, requiring at least 10 assets on a date. The pooled Spearman correlation is secondary. The preregistered primary horizons are 5, 20, and 90 days as applicable; 365 days is descriptive only. The 5-day robustness check starts the future window at `t+2`.

To estimate the coin-specific timing contribution, each asset's valid returns are shuffled 500 times while its missing-day mask and the real-date universe membership are held fixed; features are rebuilt after each shuffle. The primary shuffle contrast is `D(h) = real correlation - mean shuffled correlation`. A market-preserving sensitivity shuffles each coin's return after subtracting that day's cross-asset median, then adds the median back on the original date. The preregistration notes the equal-market-sensitivity assumption as a limitation.

Uncertainty is estimated with a circular stationary bootstrap of dates and percentile 95% intervals, using 2,000 resamples and block length `max(30, 2h)`, with seed `20261223`. Real and shuffled series share resampled dates. The 20-vs-90-day contrast is resampled jointly with block length 180. A preregistered simulation gate checks calibration; fallback inference and the decision rules are specified in [`PREREG.md`](PREREG.md).

## Results

No confirmatory study results are reported yet. Fill every item from the analysis output before making a conclusion; do not infer results from demos, QC reports, or preregistered predictions.

- **Data and QC:** TODO — report sample counts, date coverage, exclusions, missing-data drops, and QC status.
- **P1a (5-day variance-vs-directional ranking):** TODO — report both correlations, their preregistered contrast, interval, and decision (supported / refuted / cannot tell).
- **P1b (20-day variance-vs-directional ranking):** TODO — report both correlations, their preregistered contrast, interval, and decision (supported / refuted / cannot tell).
- **P2 (20-to-90-day timing decay):** TODO — report `D(20)`, `D(90)`, their contrast, interval, and decision (supported / refuted / cannot tell).
- **Shuffle floor share:** TODO — report only as descriptive and only when the real interval is above zero, per preregistration.
- **Market-preserving shuffle sensitivity:** TODO — report the contrast and interval, or state why it is unavailable.
- **Delisting sensitivity:** TODO — report the contrast and interval, or state why it is unavailable.
- **5-day `t+2` robustness check:** TODO — report the result, or state why it is unavailable.
- **365-day descriptive analysis:** TODO — report descriptive estimates without an interval, or state why unavailable.
- **Simulation gate and inference fallback:** TODO — report the gate outcome and whether the preregistered inference procedure or fallback was used.

## How to reproduce

Requires Python 3.12 and `uv` (dependency versions are pinned in `uv.lock`). From the repository root:

```sh
uv sync
uv run python p1_floor/fetch_klines.py
uv run python p1_floor/build_panel.py
uv run python p1_floor/build_universe.py
uv run pytest
```

The fetch step downloads Binance data and verifies checksums. The panel and universe steps prepare the analysis inputs under `data/`. They do **not** run the preregistered statistical analysis. TODO: add and document the command that runs the complete analysis, writes all result artifacts, and enables exact reproduction of every result above. Until then, the confirmatory analysis is not reproducible end to end from this README.

## What I am not claiming

- This is not evidence of a profitable trading strategy, a usable forecast, or returns after fees, slippage, and execution constraints.
- Ranking association is not causality and does not establish that any phenomenon causes future market behavior.
- Results from this selected Binance spot USDT universe and evaluation period do not automatically generalize to other venues, assets, time periods, or markets.
- Shuffling is a diagnostic comparison, not proof that asset-specific information has been isolated without assumptions; the market-preserving variant assumes equal market sensitivity.
- A result that is inconclusive under the preregistered rule is not evidence that the effect is absent.

## License

- **Code:** MIT License; see [`LICENSE`](LICENSE).
- **Derived Binance outputs:** CC BY-NC-SA 4.0. TODO: add the license text and attribution details for distributed derived outputs, and identify which files are covered. Binance data-source terms may also apply; review them before redistribution.
