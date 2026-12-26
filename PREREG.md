# Pre-registration: The Floor Test (crypto, v1)

## Questions
1. Is future variance easier to rank from past variance than future return
   is from past return, at the same horizon?
2. Does coin-specific timing information fade from 20 to 90 days?

## Seen before writing
- LightWater's published US equity results.
- First timestamps of BTCUSDT 2024-12 and 2025-01. No prices viewed.
- That one old BTTUSDT file exists. AI review of an earlier draft.

## Data and sample
- Binance spot USDT pairs, daily candles, UTC.
- Raw data from 2019-01-01 (warm-up). Dates t from 2020-01-01 to
  2024-12-31 minus h, so every future window ends by 2024-12-31.
- Universe for month M: top 50 by summed quote volume over the last 30
  days of month M-1, among assets with at least 90 valid daily bars.
- Excluded bases: stablecoins by peg design, fiat currencies, leveraged
  tokens, gold-backed and wrapped/staked duplicates. The explicit list is
  committed before any return is computed.
- A gap over 7 days starts a new asset ID.
- Missing bar: no row, zero volume or no close. Any missing return in a
  past or future window drops that coin-date. Drops are counted.
- Delisting: primary drops unfinished windows. Sensitivity keeps those
  with 3+ days, scaling variance by h/days.

## Measures
- r_t = ln(close_t / close_t-1).
- Past window r_(t-h+1)..r_t. Future window r_(t+1)..r_(t+h).
- Realised variance = sum of r squared. h-day return = sum of r.
- t steps daily. Primary: Spearman per date (10+ coins), unweighted mean.
- Secondary: pooled Spearman.
- Robustness at h = 5: future window starts at t+2.

## Shuffle
- 500 shuffles of each coin's valid returns (2019-2024). Missing-day mask
  and universe membership stay at real dates. Features are rebuilt.
- D(h) = real correlation - mean shuffled correlation (primary measure).
- Floor share = shuffled / real, descriptive, only if real interval > 0.
- Market-preserving version: m_t = median return that day; shuffle only
  each coin's r - m, then add m_t back at its real date. Assumes equal
  market sensitivity, which is a limitation.

## Uncertainty
- Stationary bootstrap of dates, circular, percentile 95% interval,
  2000 resamples, mean block max(30, 2h). Seed 20261223.
- Real and shuffled series use the same resampled dates. P2 is resampled
  jointly with mean block 180 (only about 9 blocks: weak).
- Simulation gate, 2000 trials: 50 coins, 1825 days, different volatility
  levels and market sensitivities, clustered volatility, shared crash
  days, Student-t(4) shocks. False positives (independent data) 3.5-6.5%;
  coverage 93-97% against a long-run value.
- If it fails: Newey-West with lag 2h. If that fails: cannot tell.

## Predictions (primary measure)
P1a (h=5):  mean(rho_var) - abs(mean(rho_dir)) > 0.25
P1b (h=20): mean(rho_var) - abs(mean(rho_dir)) > 0.40
P2: D(20) - D(90) > 0
For each: Supported if the whole interval is above the line, Refuted if
wholly below, otherwise cannot tell.
h = 365 is descriptive only, with no interval.

## My own guess
- 20-day variance correlation: 0.55, range 0.40 to 0.70, because hype and
  universe turnover should outweigh wide differences between coins.
  Suggested by Claude, adopted by me.

## Unsealing 2025 onward
Once, only after v1 results are committed and the next pre-registration
is frozen.

## Changes
Any later change is listed here with date and reason.
- 2026-12-23: ran a BTC/ETH/DOGE teaching demo (2020) before calibration and before committing the exclusion list. No claims use it; none of the three is in an excluded class.
- 2026-12-25: clarifications before any result. Gaps count valid bars only. The market median uses all non-excluded assets. Jointly resampled series use their common dates.
