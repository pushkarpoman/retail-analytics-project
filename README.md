# End-to-End Retail Analytics: Sales Forecasting and Customer Segmentation

This project now follows the full analytics stack you want to present in interviews: SQL, Python, Excel, Power BI-ready assets, Streamlit, Plotly, K-Means segmentation, and ARIMA forecasting.

It simulates a retail analytics engagement from raw transactional data to stakeholder-facing outputs:

- cleaned datasets
- SQL-ready tables
- Excel workbook
- SQLite database
- ARIMA forecast
- Streamlit dashboard
- Power BI build kit
- executive presentation content

## Business Goal

A retail company wants to:

- analyze revenue and profit across countries, regions, and categories
- identify valuable and at-risk customers
- forecast short-term sales for inventory planning
- convert data into clear business actions

## Stack Used

### Data Storage and Extraction

- CSV for raw and processed files
- SQLite database for a portable SQL layer
- SQL scripts for cleaning, business queries, and BI views

### Data Processing and Analysis

- Python
- Pandas
- NumPy
- Datetime feature engineering

### Visualization

- Matplotlib
- Seaborn
- Plotly
- Streamlit
- Power BI-ready assets

### Machine Learning and Forecasting

- Scikit-learn for K-Means clustering
- StandardScaler for RFM normalization
- Statsmodels for ARIMA forecasting

### Version Control and Deployment

- Git
- GitHub
- Vercel for the portfolio landing page
- Streamlit app included for Streamlit Community Cloud deployment

## Project Structure

```text
Retail-Analytics-Project/
├── .streamlit/
├── dashboard/
├── data/
│   ├── processed/
│   ├── raw/
│   └── sqlite/
├── notebooks/
├── outputs/
│   ├── excel/
│   ├── figures/
│   └── reports/
├── presentation/
├── site-assets/
├── sql/
├── src/
├── streamlit_app.py
├── README.md
├── requirements.txt
└── vercel.json
```

## Workflow

1. Business understanding
2. Data collection
3. Data cleaning and preparation
4. Exploratory data analysis
5. Customer segmentation with RFM + K-Means
6. Sales forecasting with ARIMA
7. Dashboard development in Streamlit and Power BI
8. Deployment and sharing

## What The Pipeline Produces

Run the generator and analysis scripts:

```bash
python src/generate_dataset.py
python src/run_analysis.py
```

Then launch the interactive app:

```bash
streamlit run streamlit_app.py
```

### Generated Data Assets

- `data/raw/retail_transactions.csv`
- `data/processed/clean_retail_transactions.csv`
- `data/processed/monthly_sales.csv`
- `data/processed/rfm_segments.csv`
- `data/processed/rfm_cluster_profiles.csv`
- `data/processed/sales_forecast.csv`
- `data/processed/top_products.csv`
- `data/processed/top_customers.csv`
- `data/processed/country_performance.csv`
- `data/processed/category_performance.csv`
- `data/processed/forecast_diagnostics.json`
- `data/sqlite/retail_analytics.db`
- `outputs/excel/retail_analytics_workbook.xlsx`

### Reporting Assets

- `outputs/figures/*.png`
- `outputs/reports/executive_summary.md`
- `dashboard/powerbi_build_guide.md`
- `dashboard/powerbi_measures.dax`
- `dashboard/powerbi_theme.json`
- `presentation/executive_presentation.md`

## Analysis Included

### 1. Data Cleaning and Preparation

- removes missing `CustomerID`
- filters invalid quantities and prices
- calculates `SalesAmount` and `Profit`
- creates `Year`, `Month`, `Quarter`, `Weekday`, and order-level features

### 2. Exploratory Data Analysis

- monthly revenue and profit trends
- country and region performance
- category profitability
- top products and top customers

### 3. Customer Segmentation

- calculates Recency, Frequency, and Monetary values
- scales RFM variables
- applies K-Means clustering
- labels customers as `Champions`, `Loyal`, `Occasional`, and `At Risk`
- assigns business actions to each segment

### 4. ARIMA Forecasting

- aggregates monthly sales
- checks stationarity using ADF tests
- fits an ARIMA `(1,1,1)` model using `statsmodels`
- predicts the next 6 months with confidence intervals

### 5. Dashboard Development

- Streamlit app with Plotly visuals in [`streamlit_app.py`](c:/Users/PUSHKAR/Desktop/Daproj/streamlit_app.py)
- Power BI-ready build kit in [`dashboard/powerbi_build_guide.md`](c:/Users/PUSHKAR/Desktop/Daproj/dashboard/powerbi_build_guide.md)

## Power BI Deliverable

This repo includes a real Power BI handoff package:

- import-ready CSV files
- DAX measures
- theme JSON
- build guide

Important note:

- a `.pbix` file itself is not generated automatically because Power BI Desktop is a desktop authoring tool
- the repo gives you everything needed to assemble the final dashboard quickly in Power BI Desktop

## Streamlit Deliverable

The Streamlit app includes:

- KPI cards
- region and category filters
- Plotly trend charts
- customer segmentation scatter plot
- top products and top customers tables
- ARIMA forecast visualization

## Current Project Status

Implemented in code:

- SQL scripts
- Python analysis pipeline
- K-Means customer segmentation
- ARIMA forecast with `statsmodels`
- Excel workbook export
- SQLite database export
- Streamlit app with Plotly
- GitHub repository
- deployed portfolio landing page

Power BI status:

- Power BI-ready package is included
- final `.pbix` still needs to be assembled in Power BI Desktop

## Interview Story

### Situation

The retailer lacked clear visibility into customer behavior, seasonality, and near-term demand.

### Task

Build an analytics solution that explains past performance, segments customers, and supports planning.

### Action

I cleaned transaction data using SQL and Python, built RFM-based customer clusters with K-Means, forecasted sales using ARIMA, created a Streamlit dashboard with Plotly, and prepared Power BI-ready assets for business reporting.

### Result

The project identifies top regions, profitable categories, high-value customers, and the next 6 months of expected sales, helping support retention, marketing, and inventory decisions.

## Germany-Focused Relevance

This project is especially strong for applications in Germany because it demonstrates:

- structured and well-documented workflow
- SQL and BI proficiency
- business-focused storytelling
- customer analytics and demand planning
- strong portfolio presentation with reproducible outputs

## Resume Bullets

- Built an end-to-end retail analytics solution using SQL, Python, Streamlit, Plotly, and Power BI-ready assets to analyze customer behavior and business performance.
- Implemented RFM-based customer segmentation with K-Means clustering, identifying high-value and at-risk segments for targeted retention and marketing actions.
- Developed a 6-month ARIMA sales forecasting model in `statsmodels` to support demand planning and inventory decisions.
- Exported analysis outputs to SQLite and Excel for business users and prepared a Power BI handoff package with DAX measures and theme configuration.
