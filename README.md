# AI-Powered Data Quality Monitoring Platform

## 1. Project Overview

The **AI-Powered Data Quality Monitoring Platform** is an end-to-end data engineering and analytics solution built on Azure Databricks.

The platform is designed to ingest raw business data, validate its quality, isolate defective records, generate trusted analytical datasets, and provide visibility into data quality through Power BI.

An AI-powered Data Quality Agent is planned as an intelligent layer on top of the pipeline. It will help data engineers understand quality failures, investigate their root causes, and receive actionable recommendations.

### Business Problem

Enterprise data pipelines frequently encounter problems such as:

- Missing or null values.
- Duplicate business records.
- Invalid business attributes.
- Incorrect data types and formats.
- Negative or inconsistent numerical values.
- Inconsistent source-system data.
- Data discrepancies between processing layers.

Traditional data quality processes often rely on hardcoded validation logic, manual investigation, and static reports.

This project aims to establish a reusable, configurable, and observable data quality framework, with AI-assisted investigation and recommendations.

## 2. Project Objectives

1. Build a scalable data ingestion framework using Azure Databricks and Auto Loader.
2. Implement a Medallion Architecture using Bronze, Silver, and Gold layers.
3. Develop a configurable data quality validation framework.
4. Automatically separate valid and invalid records.
5. Maintain data quality audit results and batch-level execution status.
6. Reconcile data across processing layers.
7. Build Power BI dashboards for data quality monitoring.
8. Implement an AI agent to explain failures and recommend corrective actions.

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Cloud platform | Microsoft Azure |
| Data lake | Azure Data Lake Storage Gen2 |
| Data engineering | Azure Databricks |
| Processing language | Python, PySpark, SQL |
| Storage format | Delta Lake |
| Governance | Unity Catalog |
| Ingestion | Databricks Auto Loader |
| Architecture | Medallion Architecture |
| Reporting | Microsoft Power BI |
| AI layer | LLM-powered Data Quality Agent (planned) |
| Version control | Git and GitHub |
| Orchestration | Databricks Workflows / Azure orchestration (planned) |

## 4. High-Level Architecture

```text
                SOURCE SYSTEMS
                       |
                       v
             ADLS Gen2 / CSV Files
                       |
                       v
              AZURE DATABRICKS
                       |
                AUTO LOADER
                       |
                       v
                BRONZE LAYER
             Raw data + metadata
                       |
                       v
                 SILVER LAYER
               Data Validation
                       |
                +------+------+
                |             |
                v             v
             CLEAN         QUARANTINE
              DATA           DATA
                |
                v
                GOLD LAYER
          Business Aggregations
                |
          +-----+-------+
          |             |
          v             v
       POWER BI      AI AGENT
       REPORTS       (Planned)
          |             |
          v             v
     Data Quality   Investigation,
      Monitoring    Explanations &
                    Recommendations
```

## 5. Data Architecture — Medallion Layers

### Bronze Layer — Raw Data Ingestion

The Bronze layer stores source records with ingestion metadata.

**Responsibilities:**

- Ingest CSV files using Auto Loader.
- Support triggered batch processing using `availableNow`.
- Preserve raw source values.
- Capture source file lineage.
- Capture ingestion timestamps.
- Generate content fingerprints for record comparison.
- Maintain batch-level ingestion status.

**Table:**

`dq_agent.bronze.orders_raw`

Important metadata fields:

- `batch_id`
- `source_file`
- `source_file_modification_time`
- `ingestion_timestamp`
- `record_hash`

### Silver Layer — Data Quality and Cleansing

The Silver layer applies validation rules and separates valid records from rejected records.

**Implemented validation rules:**

| Rule ID | Validation | Severity |
|---|---|---|
| DQ01 | Customer ID must not be null | Critical |
| DQ02 | Order date must be valid | Critical |
| DQ03 | Amount must be non-negative | High |
| DQ04 | Status must belong to accepted values | High |
| DQ05 | Order ID must be unique within a batch | Critical |

Accepted order statuses:

- COMPLETED
- PENDING
- CANCELLED
- RETURNED

**Clean records:**

`dq_agent.silver.orders_clean`

**Rejected records:**

`dq_agent.silver.orders_quarantine`

Rejected records retain their failure reasons for investigation and audit.

### Gold Layer — Business Aggregations

The Gold layer contains business-ready analytical datasets.

Revenue is calculated using COMPLETED orders only.

**Gold tables:**

| Table | Purpose |
|---|---|
| `dq_agent.gold.daily_sales_summary` | Daily revenue and completed order metrics |
| `dq_agent.gold.product_sales_summary` | Product-level sales performance |
| `dq_agent.gold.customer_sales_summary` | Customer-level sales performance |

Gold datasets are batch-scoped to support reconciliation and controlled reprocessing.

## 6. Monitoring and Control Framework

The project maintains dedicated monitoring tables.

### Batch Control

`dq_agent.monitoring.batch_control`

Tracks:

- Batch ID.
- Source location.
- Bronze execution status.
- Silver execution status.
- Gold execution status.
- Source and Bronze record counts.
- Execution timestamps.
- Error information.

### Data Quality Rules

`dq_agent.monitoring.dq_rules`

Stores validation rule definitions, descriptions, severity, activation status, and rule parameters.

### Data Quality Results

`dq_agent.monitoring.dq_results`

Stores individual rule failures, including:

- Validation run ID.
- Batch ID.
- Rule ID.
- Column name.
- Severity.
- Failure reason.
- Validation timestamp.

This creates an audit trail for data quality investigations.

## 7. Notebook Structure

The repository is organized into seven notebooks.

| Notebook | Responsibility |
|---|---|
| `01_create_project_structure` | Create schemas and landing volume |
| `02_generate_orders_dataset` | Generate test orders and inject defects |
| `03_create_control_tables` | Create monitoring and DQ rule tables |
| `04_bronze_ingestion` | Ingest source data using Auto Loader |
| `05_silver_data_quality` | Validate, cleanse, and quarantine records |
| `06_gold_aggregations` | Generate business aggregations |
| `07_data_reconciliation` | Reconcile data across processing layers |

### Execution Sequence

```text
01 → 02 → 03 → 04 → 05 → 06 → 07
```

Notebooks 01–03 establish the project and test data. Notebooks 04–07 execute the data processing pipeline.

## 8. Power BI — Data Quality Monitoring Dashboard

### Objective

The Power BI report will provide a centralized view of pipeline health, data quality performance, and business data reliability.

It will enable data engineers, business analysts, and stakeholders to monitor data quality without querying individual Delta tables.

### Proposed Dashboard Pages

#### Page 1 — Executive Overview

High-level view of data quality and pipeline health.

Proposed KPIs:

- Total records processed.
- Valid records.
- Rejected records.
- Data quality pass percentage.
- Active data quality failures.
- Successful batches.
- Failed batches.

Suggested visualizations:

- Overall data quality score.
- Clean versus quarantined records.
- Batch execution status.
- Data quality trend over time.

#### Page 2 — Data Quality Rule Analysis

Provides detailed visibility into validation failures.

Visualizations:

- Failures by rule ID.
- Failures by severity.
- Failure distribution by column.
- Rule-wise pass/fail trends.
- Most frequently failing rules.

Users should be able to filter by batch, date, rule, and severity.

#### Page 3 — Pipeline Monitoring

Provides an operational view of ingestion and processing.

Visualizations:

- Batch execution history.
- Bronze, Silver, and Gold status.
- Source versus Bronze record counts.
- Processing status by batch.
- Failed batch details.
- Processing trends.

#### Page 4 — Data Reconciliation

Highlights discrepancies between processing layers.

Metrics:

- Bronze record count.
- Silver clean record count.
- Silver quarantine count.
- Completed order count.
- Silver revenue.
- Gold revenue.
- Reconciliation status.

#### Page 5 — Quarantine Analysis

Allows users to investigate defective records.

Details:

- Order ID.
- Batch ID.
- Failed validation rule.
- Failure reason.
- Severity.
- Source file.
- Validation timestamp.

### Proposed Power BI Data Sources

- `dq_agent.monitoring.batch_control`
- `dq_agent.monitoring.dq_rules`
- `dq_agent.monitoring.dq_results`
- `dq_agent.silver.orders_clean`
- `dq_agent.silver.orders_quarantine`
- `dq_agent.gold.daily_sales_summary`
- `dq_agent.gold.product_sales_summary`
- `dq_agent.gold.customer_sales_summary`

**Implementation status:** Dashboard design and data-source mapping are defined. Power BI report development, semantic modelling, and deployment are future implementation tasks.

## 9. AI Data Quality Agent

### Objective

The AI Data Quality Agent will provide an intelligent interface for investigating data quality problems.

Instead of requiring engineers to manually inspect multiple tables, the agent will retrieve quality metrics, interpret failures, explain potential causes, and recommend corrective actions.

### Proposed Agent Architecture

```text
             USER QUESTION
                   |
                   v
             AI AGENT
                   |
                   v
          INTENT CLASSIFICATION
                   |
          +--------+---------+
          |                  |
          v                  v
     METRIC QUERY       FAILURE ANALYSIS
          |                  |
          v                  v
     DELTA TABLES       DQ RESULTS
          |                  |
          +--------+---------+
                   |
                   v
             CONTEXT BUILDER
                   |
                   v
                  LLM
                   |
                   v
          RECOMMENDATION ENGINE
                   |
                   v
             AGENT RESPONSE
```

### Agent Capabilities

#### 1. Data Quality Investigation

Example user question:

"Why did batch BATCH_001 fail data quality validation?"

Expected agent behaviour:

- Retrieve the batch execution information.
- Query the DQ results table.
- Group failures by rule and severity.
- Explain the most significant failures.
- Summarize the affected records.

#### 2. Root Cause Analysis

Example:

"Why are customer IDs missing?"

The agent should:

- Identify the affected records.
- Examine source file and batch lineage.
- Identify patterns in the failures.
- Distinguish observed facts from possible explanations.
- Recommend further investigation where evidence is insufficient.

#### 3. Intelligent Recommendations

Example:

"How can I reduce duplicate order IDs?"

Potential recommendations:

- Investigate duplicate generation in the source system.
- Validate business-key generation logic.
- Introduce source-level uniqueness constraints.
- Add duplicate detection before downstream processing.

Recommendations must be based on retrieved data and approved business rules.

#### 4. Natural Language Data Quality Queries

Example questions:

- How many records failed validation in the latest batch?
- Which data quality rule has the highest failure count?
- What percentage of records passed validation?
- Which products generated the highest completed-order revenue?
- Are there any unresolved critical data quality issues?

### Proposed Agent Tools

The agent can expose controlled tools such as:

| Tool | Responsibility |
|---|---|
| `get_batch_status` | Retrieve batch execution status |
| `get_dq_summary` | Retrieve data quality metrics |
| `get_rule_failures` | Retrieve failures by rule |
| `get_quarantined_records` | Inspect rejected records |
| `get_reconciliation_status` | Retrieve reconciliation results |
| `get_failure_patterns` | Identify recurring failure patterns |
| `generate_recommendations` | Generate evidence-backed recommendations |

### Suggested AI Implementation Stack

- Python for agent orchestration.
- Databricks SQL or Spark SQL for data retrieval.
- An LLM for reasoning and explanation.
- Function/tool calling for controlled access to data.
- Unity Catalog for data governance and access control.
- Structured JSON responses for predictable agent outputs.

The LLM should not independently execute arbitrary SQL or modify production tables.

### Agent Safety and Governance

The agent should follow these principles:

1. Use read-only access for investigation by default.
2. Restrict queries to approved tables and columns.
3. Validate generated SQL before execution.
4. Never expose sensitive customer information unnecessarily.
5. Clearly distinguish data-backed findings from hypotheses.
6. Require human approval before executing remediation actions.
7. Log agent queries, tool invocations, and recommendations.

**Implementation status:** Agent architecture and functional requirements are defined. Agent orchestration, tool implementation, LLM integration, and deployment remain future development work.

## 10. Data Quality Metrics

The platform can calculate the following metrics:

### Record-level Quality

**Pass percentage**

`Clean Records / Total Records × 100`

**Failure percentage**

`Quarantined Records / Total Records × 100`

### Rule-level Quality

- Total rule failures.
- Failure count by rule.
- Failure count by severity.
- Failure count by source.
- Rule pass percentage.

### Pipeline Reliability

- Batch success rate.
- Bronze ingestion success rate.
- Silver processing success rate.
- Gold processing success rate.
- Reconciliation success rate.

Metrics should be calculated at the appropriate batch or reporting-period grain to avoid double counting.

## 11. Repository Structure

```text
ai-data-quality-platform/
│
├── notebooks/
│   ├── 01_create_project_structure.py.ipynb
│   ├── 02_generate_orders_dataset.py.ipynb
│   ├── 03_create_control_tables.py.ipynb
│   ├── 04_bronze_ingestion.py.ipynb
│   ├── 05_silver_data_quality.py.ipynb
│   ├── 06_gold_aggregations.py.ipynb
│   └── 07_data_reconciliation.py.ipynb
│
├── powerbi/
│   └── README.md
│
├── ai-agent/
│   └── README.md
│
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   └── data_quality_rules.md
│
├── tests/
│   └── README.md
│
├── README.md
└── .gitignore
```

## 12. Future Enhancements

Potential extensions include:

- Support for multiple source systems and file formats.
- Streaming data quality validation.
- Metadata-driven validation rules.
- Schema drift detection.
- Automated anomaly detection.
- Data quality trend forecasting.
- AI-assisted root cause analysis.
- Human-approved remediation workflows.
- Automated pipeline orchestration.
- CI/CD deployment using Azure DevOps.
- Power BI alerting and operational notifications.

## 13. Project Status

| Component | Status |
|---|---|
| Azure infrastructure | Created |
| Unity Catalog configuration | Created |
| Bronze ingestion prototype | Implemented |
| Silver data quality framework | Implemented |
| Quarantine framework | Implemented |
| Gold aggregations | Implemented |
| Batch control and DQ audit | Implemented |
| Data reconciliation | Implemented |
| Power BI dashboard | Planned |
| AI agent architecture | Designed |
| AI agent implementation | Planned |
| Production orchestration and CI/CD | Future enhancement |

## 14. Conclusion

The AI-Powered Data Quality Monitoring Platform establishes a foundation for reliable enterprise data processing.

By combining Azure Databricks, Delta Lake, Unity Catalog, Power BI, and an AI-assisted investigation layer, the platform aims to move beyond traditional rule-based validation toward intelligent, observable, and explainable data quality management.

The long-term vision is to build a Data Quality Agent that not only identifies data problems but also helps engineers understand why they occur, assess their impact, and determine the most appropriate corrective action.
