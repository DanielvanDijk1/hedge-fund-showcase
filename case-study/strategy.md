# Strategy: momentum v1

This page describes the single strategy currently implemented. It is a
deliberately simple baseline chosen to test the infrastructure, not an attempt
at a finished investment product. This is a personal learning and research
project. It does not manage money for anyone else and has only been run in a
paper-trading account. 

## The idea

Cross-sectional momentum: assets that have done well over the past year tend,
on average, to keep doing relatively well over the next month. The strategy
ranks a small universe of US stocks on that signal once a month and
holds the leaders.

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

A total-return proxy for the S&P 500, using the adjusted close of a broad
S&P 500 ETF (^GSPC).

## Results

The full-history baseline used fixed 12-1 momentum settings (top five, equal
weight, monthly rebalance) over 2010-01-04 to 2026-10-08, compared with an ^GSPC
total-return proxy. These are hypothetical research simulations.

| Metric | Strategy | Benchmark |
|---|---:|---:|
| Annualised return | 23.19% | 12.28% |
| Annualised volatility | 22.52% | 15.44% |
| Sharpe ratio (rf = 0%) | 1.04 | 0.83 |
| Max drawdown | -32.16% | -32.24% |
| Total return | 3194.52% | 596.64% |

![Baseline equity curve](../assets/images/mlflow/baseline/mlflow_baseline_equity_curve.png)\
*Baseline strategy and benchmark equity curves.*

![Baseline drawdown](../assets/images/mlflow/baseline/mlflow_baseline_drawdown.png)\
*Baseline strategy and benchmark drawdowns.*

![Baseline MLflow run overview](../assets/images/mlflow/baseline/mlflow_baseline_overview_1.png)\
*Source: MLflow run.*

The strategy had higher return and Sharpe than the benchmark, a similar
maximum drawdown, and higher volatility. Portfolio total turnover was 62.57
and average turnover was 0.01; total cost was 0.06 in the units logged by
MLflow. The cost model applies 5 bps commission plus 5 bps slippage to
rebalance turnover.

**Parameter sweep and walk-forward.** The baseline parameters were fixed in
advance. A separate in-sample sweep tested 80 combinations of lookback,
skip and holding count over 2010–2020; candidate Sharpe ratios ranged roughly
from 1.0 to 1.24, and the best combination is not presented as the strategy's
performance. The out-of-sample check used 12 annual folds, from 2015 through
2026 (a partial year ending 2026-10-08): each fold selected among the same 80
candidates using an expanding training window from 2010-01-04, then evaluated
on the next unseen year. Selected parameters changed between folds (for
example, lookback from 126 to 378 days and holding count (top_n) from 3 to 5),
suggesting the parameters are not stable.

![Parameter sweep Sharpe heatmap](../assets/images/mlflow/sweep/mlflow_sweep_sharpe_heatmap.png)\
*Sharpe ratios across the parameter sweep.*

![Parameter sweep overview](../assets/images/mlflow/sweep/mlflow_sweep_overview.png)\
*Parameter sweep overview in MLflow.*

![Walk-forward overview](../assets/images/mlflow/walkforward/mlflow_wf_overview.png)\
*Walk-forward overview in MLflow.*

![Walk-forward selected parameters](../assets/images/mlflow/walkforward/mlflow_wf_selected_params.png)\
*Parameters selected across walk-forward folds.*

![Walk-forward fold results 1](../assets/images/mlflow/walkforward/mlflow_wf_fold_results_1.png)\
*Walk-forward fold results, part 1.*

![Walk-forward fold results 2](../assets/images/mlflow/walkforward/mlflow_wf_fold_results_2.png)\
*Walk-forward fold results, part 2.*

![Walk-forward fold results 3](../assets/images/mlflow/walkforward/mlflow_wf_fold_results_3.png)\
*Walk-forward fold results, part 3.*

![Walk-forward fold results 4](../assets/images/mlflow/walkforward/mlflow_wf_fold_results_4.png)\
*Walk-forward fold results, part 4.*

Please read [Limitations](#limitations) before interpreting these numbers.


## Limitations

Please read these before reading any results.

- **Small development universe.** The strategy currently runs on a fixed list
  of ten large US stocks. This is an infrastructure test, not a
  representative investable universe.
- **Survivorship bias.** The universe is today's list of symbols, not the
  historical membership of an index. Companies that failed or were removed are
  not included, which flatters results.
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
