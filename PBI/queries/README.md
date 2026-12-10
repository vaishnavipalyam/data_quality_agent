# Power Query M queries

Create one blank query per file, open **Advanced Editor**, paste the matching `.pq` content, and name the query exactly as shown in the file.

Before using, replace:
- `YOUR_SERVER_HOSTNAME`
- `YOUR_HTTP_PATH`

Use Power BI's supported Azure Databricks connector and credential manager for authentication. The M template uses `Databricks.Catalogs`; connector function signatures can vary by connector version, so if Power BI generated a connection query for your environment, retain its connection/navigation steps and adapt only the catalog/schema/table navigation.
