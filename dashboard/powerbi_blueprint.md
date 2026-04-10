# Dashboard Blueprint

Build a 4-page Power BI or Tableau dashboard using the generated CSV files in `data/processed/`.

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

- Historical monthly sales vs 6-month forecast
- Forecast total for next 6 months
- Seasonal commentary card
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
