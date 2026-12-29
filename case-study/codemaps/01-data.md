# 01. Data and configuration

This phase downloads daily prices, reshapes them into a consistent format and checks their quality. It publishes research data only after the checks pass, so later work can rely on a known-good dataset.

```mermaid
flowchart LR
  n1["Settings Loader"] -->|settings| n3["Price Downloader"]
  n1 -->|settings| n4["Price Cleaner"]
  n1 -->|settings| n5["Data Quality Checks"]
  n1 -->|settings| n6["Research Data Publisher"]
  n2["Warehouse Setup"] -->|operational tables| n3
  n2 -->|operational tables| n5
  n3 -->|raw prices| n4
  n3 -->|load record| n6
  n4 -->|cleaned prices| n5
  n4 -->|cleaned prices| n6
  n5 -->|validation result| n6
```

| Component | What it does |
|---|---|
| Settings Loader | Loads project settings and the development symbol list. |
| Warehouse Setup | Creates the tables used to record data loads and quality checks. |
| Price Downloader | Fetches configured historical prices and records whether the download succeeded. |
| Price Cleaner | Reshapes downloaded prices into consistent rows and removes rows without closing prices. |
| Data Quality Checks | Checks the cleaned data and records a result for each validation run. |
| Research Data Publisher | Publishes prices to the research warehouse only when the latest required checks pass. |
