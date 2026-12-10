# Semantic model and report design

## Recommended tables

| Power BI query | Databricks table | Expected grain |
|---|---|---|
| BatchControl | `dq_agent.monitoring.batch_control` | One row per batch |
| DQRules | `dq_agent.monitoring.dq_rules` | One row per rule |
| DQResults | `dq_agent.monitoring.dq_results` | One row per failed rule/record or failure event |
| OrdersClean | `dq_agent.silver.orders_clean` | One row per accepted order |
| OrdersQuarantine | `dq_agent.silver.orders_quarantine` | One row per rejected source record |
| DailySalesSummary | `dq_agent.gold.daily_sales_summary` | One row per date (and any additional grouping columns) |
| ProductSalesSummary | `dq_agent.gold.product_sales_summary` | One row per product |
| CustomerSalesSummary | `dq_agent.gold.customer_sales_summary` | One row per customer |

## Relationships

Create these only after confirming key uniqueness and data types:

- `BatchControl[batch_id]` 1 → * `DQResults[batch_id]`
- `BatchControl[batch_id]` 1 → * `OrdersClean[batch_id]` (if batch_id exists)
- `BatchControl[batch_id]` 1 → * `OrdersQuarantine[batch_id]` (if batch_id exists)
- `DQRules[rule_id]` 1 → * `DQResults[rule_id]`

Use single-direction filtering from dimensions/control tables to detail tables. Do not create relationships on non-unique columns.

## Suggested pages

1. **Executive Overview:** processed, clean, quarantined, clean %, critical failures, batch status.
2. **Rule Analysis:** failures by rule, severity, and validation date.
3. **Pipeline Monitoring:** batch status matrix, source/Bronze counts, execution timestamps.
4. **Reconciliation:** Silver versus Gold completed-order count and revenue.
5. **Quarantine Explorer:** rejected records with rule/failure reason and source lineage.

## Important model checks

- Confirm actual revenue and order-count column names in the Gold tables before using the starter DAX.
- If `dq_results` contains one row per failed rule rather than one row per failed record, do not interpret `COUNTROWS(DQResults)` as distinct rejected records.
- Use distinct order counts where the business grain requires order-level counts.
- Avoid exposing customer-level or other sensitive fields to broad report audiences.
