# AI Data Quality Agent — starter implementation

A read-only Python agent that answers questions about the `dq_agent` pipeline using a small allow-list of Databricks SQL tools.

## Capabilities

- Retrieve batch execution status.
- Summarize validation failures by rule and severity.
- Retrieve rule-level failure samples.
- Inspect a limited sample of quarantined rows.
- Compare Silver completed-order metrics with Gold daily aggregates.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your Databricks SQL Warehouse connection values and OpenAI API key. Never commit `.env`.

## Run

```bash
python app.py
```

Example questions:

- `Show the status of batch BATCH_001`
- `Summarize data quality failures for BATCH_001`
- `Which rules failed in BATCH_001?`
- `Show a few quarantined records from BATCH_001`
- `Reconcile completed orders and revenue for BATCH_001`

## Design and safety

- SQL statements are static templates; batch IDs are validated before being inserted.
- Tools are read-only and return limited result sets.
- The model cannot execute arbitrary SQL or write to Delta tables.
- Treat LLM explanations as interpretations of retrieved evidence, not as proof of root cause.
- Add authentication, authorization, audit logging, rate limits, and data masking before production deployment.

## Schema assumptions to verify

This starter expects:
- `monitoring.batch_control`: `batch_id`, `bronze_status`, `silver_status`, `gold_status`, `source_count`, `bronze_count`, `error_message`, `created_at`, `updated_at`.
- `monitoring.dq_results`: `batch_id`, `rule_id`, `severity`, `failure_reason`, `validation_timestamp`.
- `silver.orders_clean` and `silver.orders_quarantine`: `batch_id`, `status`, `amount`, `order_id`.
- `gold.daily_sales_summary`: `batch_id`, `total_revenue`, `total_orders`.

If your actual notebook-generated tables use different column names, update the corresponding fixed SQL in `tools.py`. The reconciliation query assumes the Silver amount and order status columns are available and that Gold stores completed-order totals.
