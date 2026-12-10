import os
import re
from contextlib import contextmanager
from databricks import sql
from dotenv import load_dotenv

load_dotenv()

BATCH_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,80}$")


def _batch_id(value: str) -> str:
    value = str(value).strip()
    if not BATCH_ID_PATTERN.fullmatch(value):
        raise ValueError("Invalid batch_id. Use letters, numbers, underscore, or hyphen.")
    return value


@contextmanager
def connection():
    required = [
        "DATABRICKS_SERVER_HOSTNAME",
        "DATABRICKS_HTTP_PATH",
        "DATABRICKS_TOKEN",
    ]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")

    conn = sql.connect(
        server_hostname=os.environ["DATABRICKS_SERVER_HOSTNAME"],
        http_path=os.environ["DATABRICKS_HTTP_PATH"],
        access_token=os.environ["DATABRICKS_TOKEN"],
    )
    try:
        yield conn
    finally:
        conn.close()


def _fetch(query: str, limit: int = 100):
    with connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            columns = [d[0] for d in cursor.description] if cursor.description else []
            rows = cursor.fetchmany(limit)
    return [dict(zip(columns, row)) for row in rows]


def get_batch_status(batch_id: str):
    batch_id = _batch_id(batch_id)
    return _fetch(f"""
        SELECT batch_id, bronze_status, silver_status, gold_status,
               source_count, bronze_count, error_message, created_at, updated_at
        FROM dq_agent.monitoring.batch_control
        WHERE batch_id = '{batch_id}'
        LIMIT 5
    """)


def get_dq_summary(batch_id: str):
    batch_id = _batch_id(batch_id)
    return _fetch(f"""
        SELECT rule_id, severity, COUNT(*) AS failure_events,
               MAX(validation_timestamp) AS latest_failure
        FROM dq_agent.monitoring.dq_results
        WHERE batch_id = '{batch_id}'
        GROUP BY rule_id, severity
        ORDER BY failure_events DESC
        LIMIT 100
    """)


def get_rule_failures(batch_id: str, rule_id: str = ""):
    batch_id = _batch_id(batch_id)
    rule_filter = ""
    if rule_id:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", rule_id):
            raise ValueError("Invalid rule_id.")
        rule_filter = f" AND rule_id = '{rule_id}'"
    return _fetch(f"""
        SELECT *
        FROM dq_agent.monitoring.dq_results
        WHERE batch_id = '{batch_id}' {rule_filter}
        ORDER BY validation_timestamp DESC
        LIMIT 50
    """)


def get_quarantined_records(batch_id: str):
    batch_id = _batch_id(batch_id)
    return _fetch(f"""
        SELECT *
        FROM dq_agent.silver.orders_quarantine
        WHERE batch_id = '{batch_id}'
        LIMIT 20
    """)


def get_reconciliation_status(batch_id: str):
    batch_id = _batch_id(batch_id)
    return _fetch(f"""
        WITH silver_metrics AS (
            SELECT COUNT(DISTINCT order_id) AS silver_completed_orders,
                   SUM(amount) AS silver_completed_revenue
            FROM dq_agent.silver.orders_clean
            WHERE batch_id = '{batch_id}' AND status = 'COMPLETED'
        ),
        gold_metrics AS (
            SELECT SUM(total_orders) AS gold_completed_orders,
                   SUM(total_revenue) AS gold_completed_revenue
            FROM dq_agent.gold.daily_sales_summary
            WHERE batch_id = '{batch_id}'
        )
        SELECT silver_completed_orders, gold_completed_orders,
               silver_completed_revenue, gold_completed_revenue,
               silver_completed_orders = gold_completed_orders AS order_count_matches,
               ABS(COALESCE(silver_completed_revenue, 0)
                   - COALESCE(gold_completed_revenue, 0)) < 0.01 AS revenue_matches
        FROM silver_metrics CROSS JOIN gold_metrics
    """)
