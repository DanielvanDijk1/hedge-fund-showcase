# 04. Paper workflow and execution

This phase turns a frozen strategy definition into proposed portfolio targets, checks them, and calculates possible orders against current positions. The coordinated workflow stops at a local dry run; any broker submission is a separate, manually confirmed paper-only action.

```mermaid
flowchart LR
  n1["Research Data Publisher"] -->|published prices| n2["Target Portfolio Builder"]
  n2 -->|targets and metadata| n3["Target Portfolio Checker"]
  n2 -->|targets| n7["Paper Order Executor"]
  n3 -->|validation report| n7
  n4["Paper Input Checker"] -->|manifest and date checks| n2
  n4 -->|target checks| n3
  n5["Risk Limit Guard"] -->|operational limits| n6["Dry-Run Coordinator"]
  n6 -->|generate targets| n2
  n6 -->|check targets| n3
  n6 -->|dry-run request| n7
  n6 -->|workflow record| n8["Trade Ledger"]
  n7 -->|position differences| n9["Proposed Order Calculator"]
  n7 -->|risk checks| n5
  n7 -->|submission reservation| n8
```

| Component | What it does |
|---|---|
| Paper Input Checker | Checks the frozen strategy definition, dates and target details. |
| Target Portfolio Builder | Uses the frozen strategy definition and price history to create weighted targets. |
| Target Portfolio Checker | Validates target data and saves a pass-or-fail report. |
| Proposed Order Calculator | Compares targets with current positions and sorts the resulting order proposals. |
| Risk Limit Guard | Checks proposed orders against configured operational limits. |
| Trade Ledger | Stores paper workflow events, execution reservations and later records. |
| Paper Order Executor | Writes a dry-run proposal or, after explicit confirmation, submits orders to the paper broker. |
| Dry-Run Coordinator | Runs target creation, validation and a local order dry run in sequence. |

## Safety and limits

The coordinated dry run never contacts the broker. Submission is a separate manual, explicitly confirmed step, and the broker side is paper only; unexpected order outcomes require human review.
