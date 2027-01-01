# 02. Research and tracking

This phase uses retained price inputs to run strategy research, backtests and parameter studies. It keeps run details and outputs so results can be inspected later, and tests parameter choices on earlier data before evaluating later periods.

![Baseline MLflow run details](../../assets/images/mlflow/baseline/mlflow_baseline_overview_2.png)\
*Baseline research run in MLflow.*

```mermaid
flowchart LR
  n1["Research Data Publisher"] -->|price data| n2["Frozen Data Snapshot"]
  n1 -->|price data| n10["Basic Research Runner"]
  n1 -->|price data| n11["Period Backtest Runner"]
  n2 -->|verified input| n3["Backtest Engine"]
  n3 -->|portfolio changes| n4["Portfolio Accounting"]
  n3 -->|returns| n5["Performance Metrics"]
  n12["Parameter Sweep"] -->|candidate settings| n3
  n13["Walk-Forward Tester"] -->|evaluation windows| n14["Walk-Forward Evaluator"]
  n13 -->|selected settings| n3
  n14 -->|fold inputs| n3
  n13 -->|continuous evaluation| n15["Continuous Portfolio Simulator"]
  n13 -->|charts and reports| n6["Chart and Report Writer"]
  n13 -->|optional tracking| n7["Experiment Logger"]
  n16["Validation Backtest Runner"] -->|validation inputs| n3
  n17["Final Test Backtest Runner"] -->|test inputs| n3
  n18["Candidate Comparison Runner"]
  n19 -->|versioned criteria| n20["Promotion Rules"]
  n19 -->|checked inputs| n21["Evidence Input Checker"]
  n19 -->|review records| n22["Promotion Record Keeper"]
  n19 -->|optional tracking| n23["Promotion Experiment Tracker"]
  n19 -->|pinned prices| n3
  n24["Run Folder Manager"]
  n25["Run Record Keeper"]
```

| Component | What it does |
|---|---|
| Frozen Data Snapshot | Retains and verifies the exact price input used for a research run. |
| Backtest Engine | Simulates the strategy and calculates portfolio and benchmark results. |
| Portfolio Accounting | Models holdings, cash, turnover and costs between scheduled portfolio changes. |
| Performance Metrics | Calculates the return and risk measures used to describe a simulation. |
| Chart and Report Writer | Saves research settings, charts, holdings and summary measures for a run. |
| Experiment Logger | Optionally records research settings, measures and outputs in an experiment tracker. |
| Run Folder Manager | Creates a separate, uniquely named folder for each run. |
| Run Record Keeper | Records each run's inputs, progress and completion status. |
| Basic Research Runner | Calculates stock returns and momentum alongside a downloaded benchmark. |
| Period Backtest Runner | Runs a separate simulation over research, validation and test periods. |
| Parameter Sweep | Runs and ranks a grid of strategy settings without automatically promoting one. |
| Walk-Forward Tester | Selects settings on earlier data and evaluates them in later windows. |
| Walk-Forward Evaluator | Builds chronological windows, scores candidates on shared dates and evaluates each fold. |
| Continuous Portfolio Simulator | Models one portfolio across successive evaluation windows. |
| Validation Backtest Runner | Runs the strategy over the validation period. |
| Final Test Backtest Runner | Runs fixed evaluation periods, including the final test period. |
| Candidate Comparison Runner | Compares a candidate with a reference strategy using shared evidence rules. |
| Promotion Evidence Check | Compares candidate and reference results and prepares a human-review recommendation. |
| Promotion Rules | Defines versioned evaluation windows and comparison criteria. |
| Evidence Input Checker | Checks the selected criteria and retained price input before comparison. |
| Promotion Record Keeper | Saves review records and appends evaluation events to a ledger. |
| Promotion Experiment Tracker | Optionally records promotion-comparison details in an experiment tracker. |

## Safety and limits

Backtests and walk-forward results are hypothetical research, not evidence of live performance. Promotion evidence can recommend review but never promotes or deploys a strategy automatically.
