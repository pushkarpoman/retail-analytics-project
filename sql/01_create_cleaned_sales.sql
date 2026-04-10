-- Clean and standardize the transaction table.
-- Replace `retail_transactions` with your warehouse table name if needed.

WITH cleaned AS (
    SELECT
        InvoiceNo,
        StockCode,
        Description,
        Category,
        Quantity,
        InvoiceDate,
        UnitPrice,
        UnitCost,
        Quantity * UnitPrice AS SalesAmount,
        Quantity * (UnitPrice - UnitCost) AS Profit,
        CAST(CustomerID AS INTEGER) AS CustomerID,
        Country,
        Region,
        CustomerProfile,
        EXTRACT(YEAR FROM InvoiceDate) AS SalesYear,
        EXTRACT(MONTH FROM InvoiceDate) AS SalesMonth,
        CONCAT(EXTRACT(YEAR FROM InvoiceDate), '-Q', EXTRACT(QUARTER FROM InvoiceDate)) AS SalesQuarter
    FROM retail_transactions
    WHERE CustomerID IS NOT NULL
      AND Quantity > 0
      AND UnitPrice > 0
)
SELECT *
FROM cleaned;
