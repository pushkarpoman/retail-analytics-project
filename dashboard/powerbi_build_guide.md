# Power BI Build Guide

Use this folder to create the final Power BI dashboard in Power BI Desktop.

## Files to Import

- `data/processed/clean_retail_transactions.csv`
- `data/processed/monthly_sales.csv`
- `data/processed/rfm_segments.csv`
- `data/processed/rfm_cluster_profiles.csv`
- `data/processed/sales_forecast.csv`
- `data/processed/top_products.csv`
- `data/processed/top_customers.csv`
- `data/processed/country_performance.csv`
- `data/processed/category_performance.csv`

## Recommended Data Model

- `clean_retail_transactions` is the fact table
- Link `CustomerID` from `clean_retail_transactions` to `rfm_segments`
- Link date columns from `monthly_sales` and `sales_forecast` to a common calendar table
- Keep `top_products`, `top_customers`, `country_performance`, and `category_performance` as reporting tables

## Report Pages

### Page 1: Executive Overview

- KPI cards: Total Revenue, Total Profit, Customers, Orders, Average Order Value
- Line chart: Monthly revenue trend
- Bar chart: Revenue by region
- Bar chart: Profit by category

### Page 2: Sales Performance

- Matrix: Country and region performance
- Top 10 products table
- Revenue trend by category
- Slicers: Year, Quarter, Region, Category

### Page 3: Customer Segmentation

- Segment count by customer group
- Scatter: Frequency vs Monetary, legend by Segment
- Table: Segment recommended actions

### Page 4: Forecasting

- Historical revenue vs ARIMA forecast
- Forecast confidence band using `LowerCI` and `UpperCI`
- Card: Forecast revenue next 6 months

## Power BI Desktop Setup

1. Import the CSV files.
2. Apply the theme from `dashboard/powerbi_theme.json`.
3. Create the measures from `dashboard/powerbi_measures.dax`.
4. Use the executive summary from `outputs/reports/executive_summary.md` for commentary text.
