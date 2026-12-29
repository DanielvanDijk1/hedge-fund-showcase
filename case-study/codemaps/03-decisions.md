# 03. Decisions

This phase reviews saved research results against performance, risk and robustness rules. It produces a strategy verdict and a separate scorecard so validation evidence is not confused with final-test results.

```mermaid
flowchart LR
  n1["Validation Backtest Runner"] -->|validation results| n2["Strategy Verdict"]
  n3["Final Test Backtest Runner"] -->|earlier-window results| n2
  n1 -->|validation evidence| n4["Strategy Scorecard"]
  n3 -->|final-test results| n4
  n2 -->|verdict report| n4
```

| Component | What it does |
|---|---|
| Strategy Verdict | Applies performance, risk and robustness rules to available research returns and records a verdict. |
| Strategy Scorecard | Summarizes validation evidence separately from the observed final-test results. |

## Safety and limits

These reports summarize hypothetical research and do not establish live performance or trigger automatic promotion.
