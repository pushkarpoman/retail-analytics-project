# End-to-End Retail Analytics: Sales Forecasting and Customer Segmentation

This project simulates a real retail analytics engagement from raw transactions to executive recommendations. It includes SQL-style data preparation, Python-based EDA, RFM customer segmentation, seasonal sales forecasting, and dashboard-ready outputs.

## Business Goal

A retail company wants to:

- Understand which regions, categories, and products drive revenue and profit.
- Identify high-value and at-risk customers.
- Forecast short-term sales for inventory and campaign planning.
- Turn analysis into practical business actions.

## Project Structure

```text
Retail-Analytics-Project/
├── dashboard/
├── data/
│   ├── processed/
│   └── raw/
├── notebooks/
├── outputs/
│   ├── figures/
│   └── reports/
├── presentation/
├── sql/
├── src/
├── .gitignore
├── README.md
└── requirements.txt
```

## Tech Stack

- SQL for transformation and business queries
- Python for cleaning, EDA, segmentation, and forecasting
- Excel-compatible exports for quick analysis
- Power BI or Tableau for dashboards

## How To Run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Generate a reproducible synthetic retail dataset:

```bash
python src/generate_dataset.py
```

3. Run the complete analysis pipeline:

```bash
python src/run_analysis.py
```

## Outputs

The pipeline creates:

- `data/raw/retail_transactions.csv`: raw retail transactions
- `data/processed/clean_retail_transactions.csv`: cleaned dataset
- `data/processed/rfm_segments.csv`: customer segments
- `data/processed/monthly_sales.csv`: monthly sales series
- `data/processed/sales_forecast.csv`: 6-month forecast
- `outputs/figures/*.png`: portfolio-ready charts
- `outputs/reports/executive_summary.md`: business summary

## Analysis Scope

### 1. Data Cleaning

- Removes null customer IDs
- Filters negative quantity and zero-price records
- Flags cancellations and calculates net sales and profit
- Creates year, month, quarter, and order-level features

### 2. Exploratory Data Analysis

- Monthly revenue and profit trend
- Revenue by region and category
- Top products and top customers
- Seasonal patterns and order metrics

### 3. Customer Segmentation

- RFM metrics:
  - Recency
  - Frequency
  - Monetary value
- K-Means clustering on standardized RFM variables
- Interpretable segment labels such as `Champions`, `Loyal`, `At Risk`, and `Occasional`

### 4. Sales Forecasting

- Monthly aggregation
- Seasonal linear regression with time trend and month effects
- Six-month forward forecast for planning

## Interview Story

### Situation

The retailer lacked visibility into customer behavior and near-term sales demand.

### Task

Build an analytics solution that explains past performance and supports future decisions.

### Action

Created a cleaned transaction model, performed EDA, segmented customers using RFM + K-Means, and forecasted sales using a seasonal regression model.

### Result

The project shows how a business could identify its most valuable customers, focus retention efforts on at-risk segments, and improve inventory planning through demand forecasts.

## Dashboard Guidance

Use the files in [`dashboard/powerbi_blueprint.md`](c:\Users\PUSHKAR\Desktop\Daproj\dashboard\powerbi_blueprint.md) to build a dashboard with:

- KPI cards
- Category and regional performance
- Customer segment distribution
- Forecast trend

## Presentation Guidance

Use [`presentation/executive_presentation.md`](c:\Users\PUSHKAR\Desktop\Daproj\presentation\executive_presentation.md) as the content base for a PDF or PPT.

## Optional Upgrades

- Replace the synthetic data with UCI Online Retail II or Kaggle Superstore
- Publish the dashboard to Power BI Service
- Add a Streamlit app
- Add German-language documentation

## Resume Bullets

- Built an end-to-end retail analytics project using SQL, Python, and dashboard-ready outputs to analyze revenue, profitability, and customer behavior.
- Implemented RFM-based customer segmentation with K-Means clustering to identify high-value, loyal, and at-risk customer groups.
- Developed a six-month seasonal sales forecasting model to support inventory and campaign planning.
- Produced executive-ready visualizations and recommendations focused on revenue growth, retention, and operational planning.
