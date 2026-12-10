let
    // Replace these with the Server Hostname and HTTP Path from your Databricks SQL Warehouse.
    Source = Databricks.Catalogs(
        "YOUR_SERVER_HOSTNAME",
        "YOUR_HTTP_PATH",
        [Catalog = "dq_agent", Database = null, EnableAutomaticProxyDiscovery = null]
    ),
    Catalog = Source{[Name = "dq_agent", Kind = "Catalog"]}[Data],
    Schema = Catalog{[Name = "gold", Kind = "Schema"]}[Data],
    CustomerSalesSummary = Schema{[Name = "customer_sales_summary", Kind = "Table"]}[Data]
in
    CustomerSalesSummary
