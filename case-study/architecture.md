# Architecture

The tool is a pipeline of six stages. Each stage reads the output of the one
before it and writes its own artefacts, so a run can be inspected afterwards.
Stages are started by hand; nothing runs on a schedule and nothing submits
orders automatically.

![Prefect flows overview](../assets/images/prefect/prefect_flows_overview.png)

*Prefect flows overview.*

```mermaid
flowchart LR
  A["Market data"] --> B["Momentum signal"]
  B --> C["Portfolio construction"]
  C --> D["Backtest and benchmark"]
  D --> E["Paper execution"]
  E --> F["Monitoring"]
```

## 1. Data

Daily prices for a universe of 10 US large-cap stocks and the S&P500 index (^GSPC) are downloaded from Yahoo.Finance and saved in their raw
form. They are then reshaped into one row per symbol per day and run through a
set of quality checks (required columns, duplicates, sensible open/high/low/close
relationships, missing closes). Only a dataset whose latest validation run
passed is published to the local research warehouse; if the checks fail, the
previously published data stays in place. Each ingestion and validation run is
recorded with a fingerprint of the file it checked.

## 2. Signals

The strategy reads adjusted closing prices from the warehouse and computes a
cross-sectional momentum score for every symbol: the return over the
past twelve months, skipping the most recent month. Scores are calculated on
the last trading day of each month, and the symbols are ranked. Research runs
pin an exact copy of the price data they used (identified by a hash) so the same
inputs can be reloaded later.

## 3. Portfolio construction

The top five symbols by momentum score become the target portfolio, each with
an equal weight. Targets are written for the next trading session, not the
signal day. The same rule set is captured in a frozen, versioned strategy
manifest that the paper-trading tools must match exactly; any change to the
rules has to be introduced as a new version.

## 4. Backtest

The backtest starts in cash and simulates trading at the next session’s adjusted open after each month-end signal. Returns are measured open-to-open, holdings drift between rebalances, and turnover is measured against those drifted holdings. Missing prices for a held asset trigger an error rather than being filled in. Results are compared with the S&P 500 price index (^GSPC), which excludes dividends, and saved to a new, uniquely named run folder. Each run includes a manifest recording the configuration hash, dataset hash, code revision and environment details to support reproducibility.

Alongside the baseline backtest, a parameter sweep compares combinations of momentum lookback, skip period and portfolio size within a historical research window to explore sensitivity to these choices. A separate walk-forward experiment selects parameters using only earlier data, then evaluates them on the following year’s non-overlapping test window. This process repeats with an expanding training history, keeping in-sample parameter selection separate from out-of-sample evaluation. A rule-based scorecard assesses the research evidence and labels each candidate as “kill”, “refine” or “promote” to guide further review—not to authorise trading automatically.

## 5. Paper execution

For a chosen month-end, a target-weights file is generated from the frozen
manifest and then validated (correct symbols, holding count, equal weights, and
matching hashes). An executor turns targets plus current paper positions into
proposed orders, checks them against a separate set of operational risk limits
(exposure, position size, order count, minimum trade size), and writes an audit
file. By default it only does a dry run. Submitting to the paper account
requires an explicit confirmation flag and an environment "kill switch" set to
true, and the executor refuses to run while any risk limit is unset. It never
retries, cancels or replaces orders; anything unexpected stops the process and
hands over to a human.

## 6. Monitoring

After a paper rebalance, read-only tools query the paper account for order
status and positions, reconcile actual holdings against the intended targets,
and record a daily account snapshot and performance summary in a local ledger.
A daily monitor checks that market data is fresh, that expected rebalances and
validation reports exist, that no orders are stuck or rejected, and that drift,
exposure and drawdown stay within the configured limits. It reports problems
with a non-zero exit code and a dated JSON report; it has no code that can
place or change orders.
