# Strategy: momentum v1

This page describes the single strategy currently implemented. It is a
deliberately simple baseline chosen to test the infrastructure, not an attempt
at a finished investment product. 

## The idea

Cross-sectional momentum: assets that have done well over the past year tend,
on average, to keep doing relatively well over the next month. The strategy
ranks a universe of 10 US stocks on that signal once a month and
holds the leaders.

For the baseline, I chose a roughly one-year lookback (252 trading days), a
one-month skip (21 trading days) and the top five stocks with equal weights.
These are straightforward settings for testing the end-to-end infrastructure,
not a claim that this combination is optimal. The parameter-sweep and
walk-forward experiments below investigate alternative configurations
separately.

## Signal

- **12-month-minus-1-month momentum.** For each symbol, take the adjusted close
  about one month ago (21 trading days back) divided by the adjusted close about
  twelve months ago (252 trading days back), minus one. Skipping the most recent
  month is a standard way to avoid short-term reversal effects.
- The signal is computed on the final trading day of each month.

## Portfolio rules

- Rank all eligible symbols by the momentum score.
- Select the **top five**.
- Give each selected symbol an **equal weight of 20%**.
- Rebalance **monthly**, fully, and hold between rebalances.
- Trades are executed at the **next available session's open** after the
  signal date.
- Long only, no leverage.

For paper execution, the selected strategy configuration is captured in a
frozen, versioned manifest that the paper-trading tools must match exactly; any
change to its rules requires a new version. Separate research experiments may
test alternative configurations, but their results do not automatically change
the paper-trading manifest or authorise trades.

## How the backtest is accounted for

- Signals use adjusted closes; executions use adjusted opens on the next
  session. The adjusted open is derived from the raw open and that day's
  adjusted-close-to-close factor.
- Returns are measured open-to-open. Existing holdings earn their return up to
  the rebalance open before the new target weights are applied.
- The portfolio starts in cash. Holdings drift between rebalances, and turnover
  is measured by comparing the new targets with the drifted pre-trade holdings.
- Missing prices for a held asset are treated as an error, not forward-filled.
- The Sharpe ratio is the annualised mean daily excess return divided by
  annualised volatility, with the risk-free rate defaulting to 0%.
- In paper trading, orders are market orders submitted during the regular
  session, so actual simulated fills can differ from the modelled opening price.

## Benchmark

The benchmark is the S&P 500 price index (^GSPC), which excludes dividends.

## Results

The full-history baseline used 12-1 momentum settings (top five, equal weight,
monthly rebalance), held fixed throughout the baseline backtest, over
2010-01-04 to 2026-10-08, compared with an S&P500 price index (^GSPC). These
are hypothetical research simulations.

| Metric | Strategy | Benchmark |
|---|---:|---:|
| Annualised return | 23.19% | 12.28% |
| Annualised volatility | 22.52% | 15.44% |
| Sharpe ratio (rf = 0%) | 1.04 | 0.83 |
| Max drawdown | -32.16% | -32.24% |
| Total return | 3194.52% | 596.64% |

![Baseline equity curve](../assets/Artifacts/Baseline/Redacted/equity_curve.png)

*Baseline strategy equity curves.*

![Baseline drawdown](../assets/Artifacts/Baseline/Redacted/drawdown.png)

*Baseline strategy drawdowns.*

![Baseline MLflow run overview](../assets/images/mlflow/baseline/mlflow_baseline_overview_1.png)

*Source: MLflow run.*

The strategy had higher return and Sharpe than the benchmark, a similar
maximum drawdown, and higher volatility. Portfolio total turnover was 62.57
and average turnover was 0.01; total cost was 0.06 in the units logged by
MLflow. The cost model applies 5 bps commission plus 5 bps slippage to
rebalance turnover.

<!-- ARTIFACT:weight_changes:start -->

First 15 of 114 rows of weight changes. These are changes in target weights (as fractions of the portfolio), not executed trades.

| Date | AAPL | MSFT | NVDA | AMZN | GOOGL | META | JPM | XOM | JNJ | UNH | Turnover | Cost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2011-02-01 | 0.20 | 0.00 | 0.00 | 0.20 | 0.20 | 0.00 | 0.00 | 0.20 | 0.00 | 0.20 | 1.00 | 0.00 |
| 2011-03-01 | 0.00 | 0.00 | 0.20 | 0.00 | -0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.41 | 0.00 |
| 2011-12-01 | 0.00 | 0.00 | -0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.46 | 0.00 |
| 2012-02-01 | 0.00 | 0.00 | 0.00 | -0.20 | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.42 | 0.00 |
| 2012-03-01 | 0.00 | 0.20 | 0.00 | 0.20 | -0.20 | 0.00 | 0.00 | -0.20 | 0.00 | 0.00 | 0.83 | 0.00 |
| 2012-04-02 | 0.00 | 0.00 | 0.00 | -0.20 | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.43 | 0.00 |
| 2012-05-01 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | -0.20 | 0.00 | 0.42 | 0.00 |
| 2012-08-01 | 0.00 | 0.00 | 0.00 | -0.20 | -0.20 | 0.00 | 0.00 | 0.20 | 0.20 | 0.00 | 0.87 | 0.00 |
| 2012-09-04 | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.00 | 0.00 | -0.20 | 0.00 | 0.41 | 0.00 |
| 2012-10-01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.00 | -0.20 | 0.43 | 0.00 |
| 2012-11-01 | 0.00 | -0.20 | 0.00 | 0.20 | 0.00 | 0.00 | -0.20 | 0.00 | 0.00 | 0.20 | 0.85 | 0.00 |
| 2012-12-03 | 0.00 | 0.00 | 0.00 | 0.00 | -0.20 | 0.00 | 0.20 | 0.00 | 0.00 | 0.00 | 0.43 | 0.00 |
| 2013-01-02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -0.20 | 0.20 | 0.00 | 0.43 | 0.00 |
| 2013-02-01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | -0.20 | 0.47 | 0.00 |
| 2013-03-01 | -0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 | 0.00 | 0.41 | 0.00 |

Full file: [weight_changes.csv](../assets/Artifacts/Baseline/Redacted/weight_changes.csv)

<!-- ARTIFACT:weight_changes:end -->

<!-- ARTIFACT:positions:start -->

Daily positions for the baseline run. Full file: [positions.csv](../assets/Artifacts/Baseline/Redacted/positions.csv)

<!-- ARTIFACT:positions:end -->

## Parameter sweep

A separate in-sample sweep tested 80 combinations of lookback, skip and holding
count over the 2010–2020 in-sample research window; candidate Sharpe ratios
ranged roughly from 1.0 to 1.24, and the best combination is not presented as
the strategy's performance.

Ranked by in-sample Sharpe ratio, the strongest tested combination used a
126-trading-day lookback, a 10-trading-day skip and the top seven holdings. It
achieved a Sharpe ratio of 1.24, an annualised return of 25.20% and a maximum
drawdown of −29.57% over the 2010–2020 research window. These results point to
126/10/7 as the leading joint configuration under this ranking, not proof that
each setting is independently optimal or that the combination will perform best
out of sample.

![Parameter sweep Sharpe heatmap](../assets/Artifacts/Sweep/Redacted/sharpe_by_parameter.png)

*Sharpe ratios across the parameter sweep.*

![Parameter sweep drawdown heatmap](../assets/Artifacts/Sweep/Redacted/drawdown_by_parameter.png)

*Maximum drawdowns across the parameter sweep.*

<!-- ARTIFACT:sweep_results:start -->

The ten highest Sharpe ratios of 80 combinations are in-sample results (2010 to 2020), not out-of-sample performance.

| Lookback days | Skip days | Top N | Strategy annual return % | Strategy Sharpe | Strategy max drawdown % | Total turnover | Total cost |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 126 | 10 | 7 | 25.20 | 1.24 | -29.57 | 34.13 | 0.03 |
| 189 | 5 | 3 | 31.18 | 1.23 | -30.74 | 59.01 | 0.06 |
| 126 | 21 | 7 | 25.10 | 1.22 | -31.92 | 35.03 | 0.04 |
| 126 | 5 | 7 | 24.70 | 1.22 | -29.57 | 32.32 | 0.03 |
| 126 | 10 | 3 | 31.18 | 1.22 | -30.90 | 68.85 | 0.07 |
| 189 | 10 | 7 | 24.77 | 1.21 | -29.73 | 28.29 | 0.03 |
| 189 | 5 | 7 | 24.56 | 1.21 | -29.73 | 27.21 | 0.03 |
| 126 | 42 | 7 | 24.53 | 1.21 | -31.92 | 40.20 | 0.04 |
| 189 | 21 | 7 | 24.69 | 1.21 | -32.05 | 30.54 | 0.03 |
| 189 | 21 | 3 | 30.80 | 1.20 | -32.31 | 63.21 | 0.06 |

Full file: [sweep_results.csv](../assets/Artifacts/Sweep/Redacted/sweep_results.csv)

<!-- ARTIFACT:sweep_results:end -->

![Parameter sweep overview](../assets/images/mlflow/sweep/mlflow_sweep_overview.png)

*Parameter sweep overview in MLflow.*

## Walk-forward optimisation

The out-of-sample check used 12 annual folds, from 2015 through 2026 (a partial
year ending 2026-10-08): each fold selected among the same 80 candidates using
an expanding training window from 2010-01-04, then held that selection fixed
while it was evaluated on the next unseen year. Selected parameters changed
between folds (for example, lookback from 126 to 378 days and holding count
(top_n) from 3 to 5), suggesting the parameters are not stable.

![Walk-forward overview](../assets/images/mlflow/walkforward/mlflow_wf_overview.png)

*Walk-forward overview in MLflow.*

<!-- ARTIFACT:selected_parameters:start -->

The parameters selected in each fold appear in the *Selected parameters and training scores* table below. `selected_parameters.csv` repeats those values, so it is not shown as a separate table.

Full file: [selected_parameters.csv](../assets/Artifacts/Walkforward/Redacted/selected_parameters.csv)

<!-- ARTIFACT:selected_parameters:end -->

<!-- ARTIFACT:fold_results:start -->

**Fold windows**

| Fold | Train start | Train end | Test start | Test end |
|---|---|---|---|---|
| wf_2015 | 2010-01-04 | 2014-12-31 | 2015-01-01 | 2015-12-31 |
| wf_2016 | 2010-01-04 | 2015-12-31 | 2016-01-01 | 2016-12-31 |
| wf_2017 | 2010-01-04 | 2016-12-31 | 2017-01-01 | 2017-12-31 |
| wf_2018 | 2010-01-04 | 2017-12-31 | 2018-01-01 | 2018-12-31 |
| wf_2019 | 2010-01-04 | 2018-12-31 | 2019-01-01 | 2019-12-31 |
| wf_2020 | 2010-01-04 | 2019-12-31 | 2020-01-01 | 2020-12-31 |
| wf_2021 | 2010-01-04 | 2020-12-31 | 2021-01-01 | 2021-12-31 |
| wf_2022 | 2010-01-04 | 2021-12-31 | 2022-01-01 | 2022-12-31 |
| wf_2023 | 2010-01-04 | 2022-12-31 | 2023-01-01 | 2023-12-31 |
| wf_2024 | 2010-01-04 | 2023-12-31 | 2024-01-01 | 2024-12-31 |
| wf_2025 | 2010-01-04 | 2024-12-31 | 2025-01-01 | 2025-12-31 |
| wf_2026 | 2010-01-04 | 2025-12-31 | 2026-01-01 | 2026-10-08 |

**Selected parameters and training scores**

Parameters are selected by maximising a composite training score:

```text
Score = 10 × Sharpe + 0.25 × annualised return (%) − 0.05 × |maximum drawdown (%)|
```

Higher scores are preferred. Sharpe rewards return relative to volatility, annualised return adds a reward for growth, and the absolute maximum drawdown subtracts a penalty for the largest peak-to-trough loss. Return and drawdown are entered in percentage points (28.70 for a 28.70% return, not 0.2870). Selection uses training data only; the chosen parameters are then held fixed throughout the following test window. Table values are rounded, so the displayed components may not reproduce the score exactly.

| Fold | Lookback days | Skip days | Top N | Train score | Train Sharpe | Train annual return % | Train max drawdown % |
|---|---:|---:|---:|---:|---:|---:|---:|
| wf_2015 | 189 | 21 | 5 | 21.67 | 1.50 | 28.70 | -9.51 |
| wf_2016 | 252 | 10 | 3 | 23.06 | 1.46 | 37.20 | -17.44 |
| wf_2017 | 252 | 5 | 3 | 26.17 | 1.65 | 43.20 | -23.38 |
| wf_2018 | 378 | 42 | 3 | 28.84 | 1.81 | 47.23 | -21.80 |
| wf_2019 | 126 | 10 | 3 | 21.84 | 1.39 | 36.73 | -24.96 |
| wf_2020 | 126 | 10 | 3 | 22.41 | 1.44 | 36.91 | -24.96 |
| wf_2021 | 189 | 5 | 3 | 22.82 | 1.41 | 41.21 | -30.74 |
| wf_2022 | 126 | 10 | 3 | 23.88 | 1.47 | 42.95 | -30.90 |
| wf_2023 | 126 | 10 | 3 | 20.60 | 1.30 | 36.43 | -30.90 |
| wf_2024 | 126 | 10 | 3 | 22.81 | 1.41 | 40.88 | -30.90 |
| wf_2025 | 126 | 10 | 3 | 23.49 | 1.44 | 42.39 | -30.90 |
| wf_2026 | 126 | 10 | 3 | 22.49 | 1.39 | 40.49 | -30.90 |

**Out-of-sample results**

| Fold | Strategy total return % | Strategy annual return % | Strategy volatility % | Strategy Sharpe | Strategy max drawdown % | Benchmark total return % | Benchmark annual return % | Benchmark volatility % | Benchmark Sharpe | Benchmark max drawdown % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wf_2015 | 28.45 | 28.65 | 24.03 | 1.16 | -16.75 | 0.08 | 0.08 | 14.53 | 0.08 | -12.09 |
| wf_2016 | 58.56 | 59.42 | 23.61 | 2.07 | -20.12 | 10.47 | 10.60 | 11.81 | 0.90 | -10.05 |
| wf_2017 | 55.40 | 56.41 | 19.32 | 2.39 | -6.00 | 19.43 | 19.74 | 5.92 | 3.04 | -2.74 |
| wf_2018 | -3.88 | -3.90 | 34.21 | 0.06 | -35.92 | -6.89 | -6.93 | 16.60 | -0.35 | -19.53 |
| wf_2019 | 39.07 | 39.35 | 17.97 | 1.93 | -14.04 | 29.80 | 30.01 | 10.89 | 2.45 | -6.80 |
| wf_2020 | 66.23 | 66.52 | 42.75 | 1.40 | -30.90 | 15.06 | 15.11 | 24.98 | 0.68 | -32.24 |
| wf_2021 | 38.35 | 38.88 | 22.81 | 1.54 | -10.13 | 26.84 | 27.20 | 11.69 | 2.09 | -4.97 |
| wf_2022 | -6.11 | -6.18 | 24.40 | -0.14 | -17.83 | -19.86 | -20.07 | 22.35 | -0.88 | -26.73 |
| wf_2023 | 87.01 | 88.72 | 29.03 | 2.32 | -11.05 | 24.12 | 24.52 | 12.77 | 1.77 | -9.98 |
| wf_2024 | 61.16 | 61.42 | 29.49 | 1.77 | -21.48 | 24.75 | 24.85 | 12.12 | 1.89 | -8.73 |
| wf_2025 | 21.69 | 21.84 | 28.06 | 0.84 | -30.14 | 16.86 | 16.98 | 19.12 | 0.92 | -19.25 |
| wf_2026 | 6.59 | 8.71 | 17.42 | 0.57 | -13.78 | 13.09 | 17.47 | 11.76 | 1.43 | -8.66 |

**Turnover and cost**

| Fold | Avg daily turnover | Total turnover | Total cost |
|---|---:|---:|---:|
| wf_2015 | 0.02 | 5.28 | 0.01 |
| wf_2016 | 0.03 | 7.93 | 0.01 |
| wf_2017 | 0.02 | 6.07 | 0.01 |
| wf_2018 | 0.02 | 5.43 | 0.01 |
| wf_2019 | 0.02 | 5.85 | 0.01 |
| wf_2020 | 0.02 | 6.04 | 0.01 |
| wf_2021 | 0.02 | 6.16 | 0.01 |
| wf_2022 | 0.02 | 6.00 | 0.01 |
| wf_2023 | 0.03 | 7.51 | 0.01 |
| wf_2024 | 0.03 | 7.90 | 0.01 |
| wf_2025 | 0.03 | 8.65 | 0.01 |
| wf_2026 | 0.04 | 8.05 | 0.01 |

The wf_2026 fold is a partial year, with a test window ending 2026-10-08.

Full file: [fold_results.csv](../assets/Artifacts/Walkforward/Redacted/fold_results.csv)

<!-- ARTIFACT:fold_results:end -->

<!-- ARTIFACT:evaluation_returns:start -->

Combined out-of-sample daily returns, 2015-01-02 to 2026-10-08 (2959 trading days; 252 days per year, risk-free rate 0%).

| Series | Annual return % | Volatility % | Sharpe | Max drawdown % |
|---|---:|---:|---:|---:|
| Strategy (net) | 35.60 | 27.15 | 1.26 | -35.92 |
| Benchmark | 12.09 | 15.48 | 0.81 | -32.24 |

The walk-forward selected top_n = 3 in 11 of 12 folds, a more concentrated portfolio than the top-five baseline, which explains its higher return and larger maximum drawdown; the out-of-sample period covers 2015 to 2026 only.

The strategy's annualised test return beat the benchmark's in 11 of 12 folds (including the partial year).

Full file: [evaluation_returns.csv](../assets/Artifacts/Walkforward/Redacted/evaluation_returns.csv)

<!-- ARTIFACT:evaluation_returns:end -->

Please read [Limitations](#limitations) before interpreting these numbers.


## Limitations

- **Small development universe.** The strategy currently runs on a fixed list
  of 10 large US stocks. This is an infrastructure test, not a
  representative investable universe.
- **Survivorship bias.** The universe is today's list of symbols, not the
  historical membership of an index. Companies that failed or were removed are
  not included, which flatters results.
- **Price-index benchmark.** The benchmark excludes dividends and therefore
  understates the market's return.
- **No cash buffer.** The baseline is always fully invested with no rebalance
  band, so every month-end change in the ranking produces trades.
- **Paper trading only.** Execution has only been exercised against a broker's
  paper-trading environment. Paper fills are simulated and do not prove that
  the strategy could be executed at those prices with real money.
- **Retrospective data.** Adjusted prices are taken as they exist today; the
  historical availability and timing of corporate-action adjustments are not
  verified, so this is not a true point-in-time simulation.

Backtests are hypothetical research simulations, not evidence of live trading
performance. Not financial advice.
