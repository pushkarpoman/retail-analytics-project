# Dashboard Blueprint

Build a 4-page Power BI dashboard using the generated CSV files in `data/processed/` and the build assets in this folder.

## Page 1: Executive Overview

- KPI cards:
  - Total Revenue
  - Total Profit
  - Customers
  - Average Order Value
- Line chart: monthly revenue trend
- Column chart: revenue by region
- Bar chart: profit by category

## Page 2: Sales Performance

- Revenue by category
- Revenue by country
- Top 10 products by revenue
- Top 10 customers by revenue
- Slicer: year, quarter, region, category

## Page 3: Customer Segmentation

- Cluster counts by segment
- Scatter plot: frequency vs monetary colored by segment
- Table of segment KPIs:
  - Average recency
  - Average frequency
  - Average monetary value
- Recommended business action per segment

## Page 4: Forecasting

- Historical monthly sales vs ARIMA 6-month forecast
- Confidence interval using `LowerCI` and `UpperCI`
- Forecast total for next 6 months
- Inventory planning recommendation

## Suggested Visual Design

- Primary color: dark teal
- Accent color: amber
- Neutral background: light gray
- Use clean labels and business-friendly titles

## Fields To Import

- `clean_retail_transactions.csv`
- `rfm_segments.csv`
- `rfm_cluster_profiles.csv`
- `monthly_sales.csv`
- `sales_forecast.csv`
- `top_products.csv`
- `top_customers.csv`
- `country_performance.csv`
- `category_performance.csv`

## Supporting Files

- `powerbi_build_guide.md`
- `powerbi_measures.dax`
- `powerbi_theme.json`
