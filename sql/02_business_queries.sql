-- Monthly revenue and profit trend
SELECT
    DATE_TRUNC('month', InvoiceDate) AS SalesMonth,
    SUM(Quantity * UnitPrice) AS Revenue,
    SUM(Quantity * (UnitPrice - UnitCost)) AS Profit
FROM retail_transactions
WHERE CustomerID IS NOT NULL
  AND Quantity > 0
  AND UnitPrice > 0
GROUP BY 1
ORDER BY 1;

-- Revenue by region
SELECT
    Region,
    SUM(Quantity * UnitPrice) AS Revenue
FROM retail_transactions
WHERE CustomerID IS NOT NULL
  AND Quantity > 0
  AND UnitPrice > 0
GROUP BY Region
ORDER BY Revenue DESC;

-- Top 10 customers by revenue
SELECT
    CustomerID,
    SUM(Quantity * UnitPrice) AS Revenue
FROM retail_transactions
WHERE CustomerID IS NOT NULL
  AND Quantity > 0
  AND UnitPrice > 0
GROUP BY CustomerID
ORDER BY Revenue DESC
LIMIT 10;

-- Category profitability
SELECT
    Category,
    SUM(Quantity * (UnitPrice - UnitCost)) AS Profit
FROM retail_transactions
WHERE CustomerID IS NOT NULL
  AND Quantity > 0
  AND UnitPrice > 0
GROUP BY Category
ORDER BY Profit DESC;
