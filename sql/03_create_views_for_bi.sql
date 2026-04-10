-- SQLite / PostgreSQL-compatible analytical views for BI tools.

CREATE VIEW IF NOT EXISTS vw_monthly_sales AS
SELECT
    strftime('%Y-%m-01', InvoiceDate) AS sales_month,
    SUM(SalesAmount) AS revenue,
    SUM(Profit) AS profit
FROM clean_transactions
GROUP BY 1;

CREATE VIEW IF NOT EXISTS vw_top_customers AS
SELECT
    CustomerID,
    Country,
    Region,
    SUM(SalesAmount) AS revenue,
    SUM(Profit) AS profit,
    COUNT(DISTINCT InvoiceNo) AS orders
FROM clean_transactions
GROUP BY CustomerID, Country, Region
ORDER BY revenue DESC;

CREATE VIEW IF NOT EXISTS vw_category_performance AS
SELECT
    Category,
    SUM(SalesAmount) AS revenue,
    SUM(Profit) AS profit,
    COUNT(DISTINCT InvoiceNo) AS orders
FROM clean_transactions
GROUP BY Category
ORDER BY revenue DESC;
