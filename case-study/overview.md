# Overview

## What it is

This project builds the infrastructure behind a quantitative trading platform: a system that turns real-time market data into reliable, backtested investment decisions, and then carries those decisions through to paper trading and monitoring.

The priority is making the process reliable. Is the data clean? Could the strategy have made each decision using only information available at the time? Do the results hold up beyond the data used to choose its settings? Can the same experiment be reproduced?

A momentum strategy runs through the platform as a working example. The main contribution is the infrastructure around it: data checks, realistic backtest accounting, structured research experiments and safeguards between research and execution.

Future projects will add profitable trading strategies to the platform, as well as the capability to trade with real capital. The momentum strategy, in this phase, is used to build the infrastructure rather than to make profits.

## From data to trading decisions

The platform connects six stages:

1. Data pipeline — ingest historical market prices, standardise their format and validate their quality before making them available for research.

2. Signal generation — rank stocks using momentum calculated from historical prices.

3. Portfolio construction — turn those rankings into target holdings using the strategy’s selection and weighting rules.

4. Backtesting and evaluation — simulate trades and transaction costs, explore alternative settings through parameter sweeps, and evaluate parameter selections on later data through walk-forward testing.

5. Paper execution — validate proposed orders against the approved strategy and risk limits before submission.

6. Monitoring — reconcile orders and positions, and check data freshness, exposure and drawdown.

Each stage saves records that make its inputs, decisions and outputs inspectable. Workflows are started manually, and paper-order submission requires explicit authorisation.

## Explore the Case Study

- [Architecture](architecture.html) — how the pipeline works and where validation and safety checks sit.
- [Strategy and results](strategy.html) — the investment rules, backtests, parameter experiments and their limitations.
- [Lessons learned](lessons.html) — the main engineering decisions and what should improve next.
- [Code maps](codemaps/README.html) — a closer look at the components behind each stage.

## Tech stack

With this project, I have expanded my proficiency in the following technologies:

- Python with pandas and PyArrow for data handling
- DuckDB and Parquet files as a local research warehouse; SQLite for the
  paper-trading ledger
- YAML configuration files, including a frozen strategy manifest
- Prefect for manually started workflow runs; MLflow for optional experiment
  tracking
- pytest with a GitHub Actions test workflow
- Yahoo Finance for historical prices
- A broker paper-trading API (Alpaca), used for simulated orders only

Backtests are hypothetical simulations, not evidence of live performance.
