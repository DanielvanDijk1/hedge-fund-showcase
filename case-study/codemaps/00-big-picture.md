# Big picture

The system takes market prices through validation, research and strategy review, then uses a frozen strategy definition to prepare monthly target weights for a paper-trading rehearsal. Research results are hypothetical, broker operations are paper only, and monitoring records and checks the resulting paper activity.

```mermaid
flowchart LR
  n1["Market Data"] -->|prices| n2["Validated Dataset"]
  n2 -->|historical prices| n3["Research and Backtesting"]
  n3 -->|optional run details| n4["MLflow Tracking"]
  n3 -->|research results| n5["Decision Layer"]
  n2 -->|historical prices| n6["Monthly Target Weights"]
  n6 -->|target weights| n7["Paper Execution"]
  n7 -->|manual confirmed paper orders| n8["Paper Broker Account"]
  n8 -->|order status and positions| n9["Monitoring and Reconciliation"]
  n10["Prefect Orchestration"] -.->|explicit workflow run| n2
  n10 -.->|explicit workflow run| n3
  n10 -.->|dry run workflow| n7
  n10 -.->|reconciliation workflow| n9
```

| Stage | What it does | Key safeguard |
|---|---|---|
| Data layer | Downloads, cleans, checks and publishes price history. | Research data is published only after required quality checks pass. |
| Research and backtesting | Runs repeatable simulations, parameter studies and walk-forward evaluations. | Runs can retain verified inputs; walk-forward selection uses earlier data before later evaluation. |
| Decision layer | Reviews research results and separates validation evidence from final-test results. | Decisions summarize hypothetical research and do not promote a strategy automatically. |
| Monthly target construction | Uses validated prices and a frozen strategy definition to create target weights. | Strategy, date and target checks run before execution. |
| Paper execution | Calculates order proposals and can rehearse or submit paper orders. | Dry runs do not contact the broker; submission is separate, manually confirmed and paper only. |
| Monitoring and reconciliation | Records snapshots and checks orders, holdings and workflow health. | Monitoring cannot place or change orders; an order audit alone does not verify a fill. |
| Orchestration | Coordinates data, research, dry-run and reconciliation workflows. | Workflows are explicitly started; orchestration does not imply automatic scheduling. |

## Design principles

- Pin and record research inputs so a run can be inspected later.
- Keep research evidence and paper execution as distinct stages.
- Stop publication or execution when required data or risk checks fail.
- Require a separate manual confirmation for paper order submission.
- Keep promotion recommendations subject to human review.

## Where to go next

- [Data and configuration](01-data.md)
- [Research and tracking](02-research.md)
- [Decisions](03-decisions.md)
- [Paper workflow and execution](04-paper-execution.md)
- [Paper records and monitoring](05-monitoring.md)
- [Orchestration](06-orchestration.md)
