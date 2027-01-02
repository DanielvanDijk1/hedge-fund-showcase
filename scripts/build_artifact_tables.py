"""Regenerate the artifact tables in the case study from the redacted CSV files.

Each block is written between <!-- ARTIFACT:name:start --> and
<!-- ARTIFACT:name:end --> markers; anything between them is overwritten.

Usage: python scripts/build_artifact_tables.py
"""

import csv
import getpass
import math
import os
import re
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "case-study" / "strategy.md"
ARTIFACTS = ROOT / "assets" / "Artifacts"
BASELINE = ARTIFACTS / "Baseline" / "Redacted"
SWEEP = ARTIFACTS / "Sweep" / "Redacted"
WALKFORWARD = ARTIFACTS / "Walkforward" / "Redacted"

TRADING_DAYS = 252
TRAINING_SCORE_EXPLANATION = """\
Parameters are selected by maximising a composite training score:

```text
Score = 10 × Sharpe + 0.25 × annualised return (%) − 0.05 × |maximum drawdown (%)|
```

Higher scores are preferred. Sharpe rewards return relative to volatility, annualised return adds a reward for growth, and the absolute maximum drawdown subtracts a penalty for the largest peak-to-trough loss. Return and drawdown are entered in percentage points (28.70 for a 28.70% return, not 0.2870). Selection uses training data only; the chosen parameters are then held fixed throughout the following test window. Table values are rounded, so the displayed components may not reproduce the score exactly."""
FORBIDDEN_COLUMNS = {"config_hash", "child_run_id", "run_id", "manifest_hash", "execution_status"}
INTEGER_COLUMNS = {"lookback_days", "skip_days", "top_n"}
DATE_COLUMNS = {"date", "train_start", "train_end", "test_start", "test_end"}
TEXT_COLUMNS = {"label", "Series"}

# Columns not listed here (dates in weight changes, tickers, Series) keep their own name.
HEADERS = {
    "date": "Date",
    "label": "Fold",
    "train_start": "Train start",
    "train_end": "Train end",
    "test_start": "Test start",
    "test_end": "Test end",
    "lookback_days": "Lookback days",
    "skip_days": "Skip days",
    "top_n": "Top N",
    "train_score": "Train score",
    "train_sharpe_ratio": "Train Sharpe",
    "train_annualized_return_pct": "Train annual return %",
    "train_max_drawdown_pct": "Train max drawdown %",
    "avg_daily_turnover": "Avg daily turnover",
    "total_turnover": "Total turnover",
    "total_cost": "Total cost",
    "turnover": "Turnover",
    "cost": "Cost",
}
METRIC_HEADERS = {
    "total_return_pct": "total return %",
    "annualized_return_pct": "annual return %",
    "annualized_volatility_pct": "volatility %",
    "sharpe_ratio": "Sharpe",
    "max_drawdown_pct": "max drawdown %",
}
for metric, short in METRIC_HEADERS.items():
    HEADERS[metric] = short[0].upper() + short[1:]
    HEADERS[f"strategy_{metric}"] = HEADERS[f"test_strategy_{metric}"] = f"Strategy {short}"
    HEADERS[f"test_benchmark_{metric}"] = f"Benchmark {short}"

SENSITIVE = [
    re.compile(r"[A-Za-z]:[\\/]|\\\\|file:|(^|\s)~?/[\w.-]+/"),  # local paths
    re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{12,}\b", re.I),  # hashes
    re.compile(re.escape(getpass.getuser()), re.I),
]


def read_csv(path):
    # Path.is_file() ignores case on Windows, but GitHub Pages does not.
    if path.name not in os.listdir(path.parent):
        raise FileNotFoundError(f"Missing artifact: {path.relative_to(ROOT).as_posix()}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def to_iso(value):
    """Accept ISO dates or Excel serial day numbers."""
    if re.fullmatch(r"\d+(\.0+)?", value):
        return (date(1899, 12, 30) + timedelta(days=int(float(value)))).isoformat()
    return date.fromisoformat(value[:10]).isoformat()


def is_numeric(column):
    return column not in DATE_COLUMNS | TEXT_COLUMNS


def format_cell(column, value):
    value = str(value).strip()
    if any(pattern.search(value) for pattern in SENSITIVE):
        return "[redacted]"
    if not value:
        return ""
    if column in DATE_COLUMNS:
        return to_iso(value)
    if not is_numeric(column):
        return value.replace("|", "\\|")
    number = float(value)
    if column in INTEGER_COLUMNS:
        return str(int(number))
    text = f"{number:.2f}"
    return "0.00" if text == "-0.00" else text


def table(rows, columns):
    forbidden = FORBIDDEN_COLUMNS.intersection(columns)
    if forbidden:
        raise ValueError(f"Forbidden columns requested: {sorted(forbidden)}")
    lines = [
        "| " + " | ".join(HEADERS.get(c, c) for c in columns) + " |",
        "|" + "|".join("---:" if is_numeric(c) else "---" for c in columns) + "|",
    ]
    lines += ["| " + " | ".join(format_cell(c, row[c]) for c in columns) + " |" for row in rows]
    return "\n".join(lines)


def full_file(path):
    relative = Path(os.path.relpath(path, PAGE.parent)).as_posix()
    return f"Full file: [{path.name}]({relative})"


def fold_results_block(folds):
    sections = [
        ("Fold windows", ["train_start", "train_end", "test_start", "test_end"]),
        (
            "Selected parameters and training scores",
            ["lookback_days", "skip_days", "top_n", "train_score", "train_sharpe_ratio",
             "train_annualized_return_pct", "train_max_drawdown_pct"],
        ),
        (
            "Out-of-sample results",
            [f"test_{who}_{metric}" for who in ("strategy", "benchmark") for metric in (
                "total_return_pct", "annualized_return_pct", "annualized_volatility_pct",
                "sharpe_ratio", "max_drawdown_pct")],
        ),
        ("Turnover and cost", ["avg_daily_turnover", "total_turnover", "total_cost"]),
    ]
    notes = {"Selected parameters and training scores": TRAINING_SCORE_EXPLANATION}
    parts = [
        "\n\n".join(filter(None, [
            f"**{title}**", notes.get(title), table(folds, ["label", *columns]),
        ]))
        for title, columns in sections
    ]
    last = folds[-1]
    parts.append(
        f"The {last['label']} fold is a partial year, with a test window ending "
        f"{to_iso(last['test_end'])}."
    )
    parts.append(full_file(WALKFORWARD / "fold_results.csv"))
    return "\n\n".join(parts)


def selected_parameters_block(folds):
    columns = ["label", "lookback_days", "skip_days", "top_n", "train_score", "train_sharpe_ratio"]
    path = WALKFORWARD / "selected_parameters.csv"
    selected = sorted(read_csv(path), key=lambda r: to_iso(r["test_start"]))
    if table(selected, columns) == table(folds, columns):
        body = (
            "The parameters selected in each fold appear in the *Selected parameters and "
            "training scores* table below. `selected_parameters.csv` repeats those values, "
            "so it is not shown as a separate table."
        )
    else:
        body = table(selected, columns)
    return f"{body}\n\n{full_file(path)}"


def sweep_results_block():
    path = SWEEP / "sweep_results.csv"
    rows = read_csv(path)
    top = sorted(rows, key=lambda r: float(r["strategy_sharpe_ratio"]), reverse=True)[:10]
    columns = ["lookback_days", "skip_days", "top_n", "strategy_annualized_return_pct",
               "strategy_sharpe_ratio", "strategy_max_drawdown_pct", "total_turnover",
               "total_cost"]
    first = min(to_iso(r["start_date"]) for r in rows)
    last = max(to_iso(r["end_date"]) for r in rows)
    intro = (
        f"The ten highest Sharpe ratios of {len(rows)} combinations are in-sample results "
        f"({first[:4]} to {last[:4]}), not out-of-sample performance."
    )
    return f"{intro}\n\n{table(top, columns)}\n\n{full_file(path)}"


def weight_changes_block():
    path = BASELINE / "weight_changes.csv"
    rows = read_csv(path)
    record_types = {r["record_type"] for r in rows}
    if record_types != {"target_weight_change_not_executed_trade"}:
        raise ValueError(f"Unexpected record_type values: {sorted(record_types)}")
    columns = [c for c in rows[0] if c != "record_type"]
    intro = (
        f"First 15 of {len(rows)} rows of weight changes. These are changes in target "
        "weights (as fractions of the portfolio), not executed trades."
    )
    return f"{intro}\n\n{table(rows[:15], columns)}\n\n{full_file(path)}"


def positions_block():
    path = BASELINE / "positions.csv"
    read_csv(path)
    return f"Daily positions for the baseline run. {full_file(path)}"


def return_stats(returns):
    equity = peak = 1.0
    max_drawdown = 0.0
    for value in returns:
        equity *= 1 + value
        peak = max(peak, equity)
        max_drawdown = min(max_drawdown, equity / peak - 1)
    volatility = statistics.stdev(returns) * math.sqrt(TRADING_DAYS)
    return {
        "annualized_return_pct": (equity ** (TRADING_DAYS / len(returns)) - 1) * 100,
        "annualized_volatility_pct": volatility * 100,
        "sharpe_ratio": statistics.fmean(returns) * TRADING_DAYS / volatility,
        "max_drawdown_pct": max_drawdown * 100,
    }


def evaluation_returns_block(folds):
    path = WALKFORWARD / "evaluation_returns.csv"
    rows = sorted(read_csv(path), key=lambda r: to_iso(r["date"]))
    stats = [
        {"Series": name, **return_stats([float(r[column]) for r in rows])}
        for name, column in (("Strategy (net)", "portfolio_return_net"),
                             ("Benchmark", "benchmark_return"))
    ]
    wins = sum(
        float(f["test_strategy_annualized_return_pct"])
        > float(f["test_benchmark_annualized_return_pct"])
        for f in folds
    )
    intro = (
        f"Combined out-of-sample daily returns, {to_iso(rows[0]['date'])} to "
        f"{to_iso(rows[-1]['date'])} ({len(rows)} trading days; {TRADING_DAYS} days per year, "
        "risk-free rate 0%)."
    )
    summary = (
        f"The strategy's annualised test return beat the benchmark's in {wins} of "
        f"{len(folds)} folds (including the partial year)."
    )
    concentrated = sum(int(float(f["top_n"])) == 3 for f in folds)
    concentration = (
        f"The walk-forward selected top_n = 3 in {concentrated} of {len(folds)} folds, a more "
        "concentrated portfolio than the top-five baseline, which explains its higher return "
        "and larger maximum drawdown; the out-of-sample period covers "
        f"{to_iso(rows[0]['date'])[:4]} to {to_iso(rows[-1]['date'])[:4]} only."
    )
    return "\n\n".join(
        [intro, table(stats, list(stats[0])), concentration, summary, full_file(path)]
    )


def replace_block(text, name, body):
    start = f"<!-- ARTIFACT:{name}:start -->"
    end = f"<!-- ARTIFACT:{name}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) > text.index(end):
        raise ValueError(f"{PAGE.name} needs exactly one ordered marker pair for '{name}'")
    head = text[: text.index(start) + len(start)]
    tail = text[text.index(end):]
    return f"{head}\n\n{body}\n\n{tail}"


def main():
    folds = read_csv(WALKFORWARD / "fold_results.csv")
    folds.sort(key=lambda r: to_iso(r["test_start"]))
    blocks = {
        "weight_changes": weight_changes_block(),
        "positions": positions_block(),
        "sweep_results": sweep_results_block(),
        "selected_parameters": selected_parameters_block(folds),
        "fold_results": fold_results_block(folds),
        "evaluation_returns": evaluation_returns_block(folds),
    }

    raw = PAGE.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    for name, body in blocks.items():
        text = replace_block(text, name, body)
    PAGE.write_bytes(text.replace("\n", newline).encode("utf-8"))
    print(f"Updated {len(blocks)} blocks in {PAGE.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
