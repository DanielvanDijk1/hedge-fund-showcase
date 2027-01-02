# 06. Orchestration

This phase shows the conceptual handoffs between data preparation, a monthly paper dry run, manual submission, reconciliation and research review. Several workflows are started explicitly; the paper-submission step is manual rather than a Prefect flow, and the arrows do not mean one step starts the next automatically.

![Prefect data pipeline runs](../../assets/images/prefect/prefect_data_pipeline_runs.png)

*Includes one failed run, kept deliberately.*

![Prefect run tasks](../../assets/images/prefect/prefect_run_tasks.png)

*Tasks in a Prefect run.*

```mermaid
flowchart LR
  n1["Data Pipeline Flow"] -->|published data| n2["Monthly Dry-Run Flow"]
  n2 -->|reviewed proposal| n3["Manual Paper Submission"]
  n3 -->|paper order records| n4["Paper Reconciliation Flow"]
  n5["Reference Backtest Flow"] -->|research evidence| n6["Promotion Evidence Check"]
```

| Component | What it does |
|---|---|
| Data Pipeline Flow | Coordinates the price-data preparation and publishing workflow. |
| Monthly Dry-Run Flow | Rehearses the monthly target, validation and local order-planning steps. |
| Manual Paper Submission | Represents the separate, manually confirmed paper-order submission step. |
| Paper Reconciliation Flow | Checks paper-account holdings and order records after submission. |
| Reference Backtest Flow | Runs a reference strategy simulation to provide research evidence. |
| Promotion Evidence Check | Compares candidate and reference research and prepares evidence for human review. |

## Safety and limits

The paper workflow is paper-only; its dry run does not contact the broker. Research backtests are hypothetical, and promotion evidence does not automatically promote or deploy a strategy.
