# Power BI source files

This folder contains the Power Query (M) source, DAX measures, and model guidance for the Data Quality Monitoring report.

## Connect to Databricks

1. In Power BI Desktop, choose **Get data → Azure Databricks**.
2. Enter your Databricks **Server Hostname** and **HTTP Path** from the SQL Warehouse connection details.
3. Authenticate using your organization's approved method.
4. Select catalog `dq_agent`.
5. Load the tables listed in `model.md`, or use the M query templates in `queries/`.

Do not put a personal access token in a committed `.pbix`, `.pq`, or `.env` file. Use Power BI's credential store / organizational authentication.

## What is included

- `queries/`: individual Power Query M queries for the monitoring and business tables.
- `measures/DQ_Measures.dax`: starter DAX measures.
- `model.md`: relationships, grain, and report page design.

## Important

These are report source components, not a finished `.pbix`. Create the semantic model and visuals in Power BI Desktop, validate the data types and relationships, then save the report as a `.pbix` or use a PBIP project if your Power BI Desktop version supports it.

The queries assume the table names and columns documented in the project README. Verify actual column names in your Databricks workspace before publishing.
