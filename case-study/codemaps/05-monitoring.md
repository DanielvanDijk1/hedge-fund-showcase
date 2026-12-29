# 05. Paper records and monitoring

This phase records daily paper-portfolio snapshots and summarizes available history. Its monitoring tools check order status, compare paper holdings with intended targets and flag workflow issues without placing or changing orders.

```mermaid
flowchart LR
  n1["Target Portfolio Builder"] -->|target data| n2["Daily Snapshot Recorder"]
  n2 -->|saved snapshots| n6["Trade Ledger"]
  n3["Performance Reporter"] -->|recorded history| n6
  n4["Paper Order Executor"] -->|order audit| n5["Holdings Reconciler"]
  n5 -->|reconciliation record| n6
  n7["Order Status Monitor"] -->|status checks| n5
  n8["Daily Health Monitor"] -->|local records| n6
  n8 -->|configured checks| n9["Risk Limit Guard"]
  n8 -->|input checks| n10["Paper Input Checker"]
```

| Component | What it does |
|---|---|
| Daily Snapshot Recorder | Calculates and stores a dated view of the paper portfolio and its holdings. |
| Performance Reporter | Summarizes recorded snapshots and compares target holdings with available account records. |
| Holdings Reconciler | Compares intended targets and order records with paper-broker positions and order status. |
| Order Status Monitor | Checks the latest known status for paper orders and writes a report. |
| Daily Health Monitor | Checks local workflow evidence and configured limits, with optional paper-account reads. |
| Trade Ledger | Stores snapshots, orders, workflow events and reconciliation records for later review. |
| Target Portfolio Builder | Supplies the target data used when recording a daily snapshot. |
| Paper Order Executor | Supplies order audit records for reconciliation. |
| Risk Limit Guard | Supplies configured limits for reconciliation and health checks. |
| Paper Input Checker | Supplies strategy and date checks for the health monitor. |

## Safety and limits

Monitoring reads local evidence and, where selected, paper-broker state; it cannot place or change orders. Paper fills are simulated, and an order audit alone does not verify a fill or its costs.
