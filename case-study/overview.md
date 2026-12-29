# Overview

## What it is

This is a personal quant investments tool I built in my own time. It takes daily
price data for a small set of US stocks and ETFs, runs a simple momentum
strategy through a backtest, and then rehearses that strategy in a
paper-trading account with simulated orders. In the first prototype, it is paper-trading only and it does not manage money for anyone else. It is a personal learning and
research project.

## Why I built it

I built this project to understand, in detail, the steps and analyses behind quantitative research and trading. That covers the data pipeline, strategy generation and backtesting, and above all the pitfalls that can make a strategy look better on paper than it really is.

I also wanted a way to quantify the research behind my own investment decisions. Fundamental investing relies heavily on gut feeling, and a quantified, testable method seemed more robust. Building the tool myself lets me test ideas against data before acting on them.

## Tools I used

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
