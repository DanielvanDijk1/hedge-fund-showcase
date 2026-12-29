# Strategy: momentum v1

*DRAFT — personal project page*

This page describes the single strategy currently implemented. It is a
deliberately simple baseline chosen to test the infrastructure, not an attempt
at a finished investment product. This is a personal learning and research
project. It does not manage money for anyone else and has only been run in a
paper-trading account. 

## The idea

Cross-sectional momentum: assets that have done well over the past year tend,
on average, to keep doing relatively well over the next month. The strategy
ranks a small universe of US stocks and ETFs on that signal once a month and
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
S&P 500 ETF (SPY).

## Results

[ADD RESULT FROM MY BACKTEST]


## Limitations

Please read these before reading any results.

- **Small development universe.** The strategy currently runs on a fixed list
  of ten large US stocks and ETFs. This is an infrastructure test, not a
  representative investable universe.
- **Survivorship bias.** The universe is today's list of symbols, not the
  historical membership of an index. Companies that failed or were removed are
  not included, which flatters results.
- **Zero transaction costs.** The baseline assumes no commissions, spreads or
  market impact. Real trading costs would reduce returns, and a monthly full
  rebalance of five positions generates meaningful turnover.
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
