from __future__ import annotations

import json
import os
import shutil
import sqlite3
import warnings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(BASE_DIR / "outputs" / ".matplotlib"))
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller


RAW_PATH = BASE_DIR / "data" / "raw" / "retail_transactions.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "outputs" / "figures"
REPORTS_DIR = BASE_DIR / "outputs" / "reports"
EXCEL_DIR = BASE_DIR / "outputs" / "excel"
SQLITE_DIR = BASE_DIR / "data" / "sqlite"
SITE_ASSETS_DIR = BASE_DIR / "site-assets"

SEGMENT_ACTIONS = {
    "Champions": "Reward with loyalty perks, bundles, and early-access campaigns.",
    "Loyal": "Increase order value with cross-sell and upsell recommendations.",
    "Occasional": "Drive repeat purchases with win-back email and seasonal offers.",
    "At Risk": "Prioritize retention outreach and targeted discounts before churn.",
}


def ensure_dirs() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    SQLITE_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_ASSETS_DIR / "figures").mkdir(parents=True, exist_ok=True)
    (SITE_ASSETS_DIR / "reports").mkdir(parents=True, exist_ok=True)


def load_data() -> pd.DataFrame:
    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {RAW_PATH}. Run src/generate_dataset.py first."
        )
    return pd.read_csv(RAW_PATH, parse_dates=["InvoiceDate"])


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned = cleaned.dropna(subset=["CustomerID"])
    cleaned = cleaned[cleaned["Quantity"] > 0]
    cleaned = cleaned[cleaned["UnitPrice"] > 0]
    cleaned["CustomerID"] = cleaned["CustomerID"].astype(int)
    cleaned["SalesAmount"] = cleaned["Quantity"] * cleaned["UnitPrice"]
    cleaned["Profit"] = cleaned["Quantity"] * (cleaned["UnitPrice"] - cleaned["UnitCost"])
    cleaned["InvoiceDate"] = pd.to_datetime(cleaned["InvoiceDate"])
    cleaned["OrderDate"] = cleaned["InvoiceDate"].dt.date
    cleaned["Year"] = cleaned["InvoiceDate"].dt.year
    cleaned["Month"] = cleaned["InvoiceDate"].dt.month
    cleaned["MonthName"] = cleaned["InvoiceDate"].dt.strftime("%b")
    cleaned["Quarter"] = cleaned["InvoiceDate"].dt.to_period("Q").astype(str)
    cleaned["Weekday"] = cleaned["InvoiceDate"].dt.day_name()
    cleaned["RevenueBand"] = pd.cut(
        cleaned["SalesAmount"],
        bins=[0, 25, 75, 150, np.inf],
        labels=["Low", "Medium", "High", "Very High"],
    )
    cleaned["AOVBasket"] = cleaned.groupby("InvoiceNo")["SalesAmount"].transform("sum").round(2)
    cleaned.to_csv(PROCESSED_DIR / "clean_retail_transactions.csv", index=False)
    return cleaned


def build_monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.set_index("InvoiceDate")
        .resample("ME")[["SalesAmount", "Profit"]]
        .sum()
        .reset_index()
        .rename(columns={"SalesAmount": "Revenue"})
    )
    monthly["Month"] = monthly["InvoiceDate"].dt.month
    monthly["Year"] = monthly["InvoiceDate"].dt.year
    monthly["MonthLabel"] = monthly["InvoiceDate"].dt.strftime("%b %Y")
    monthly.to_csv(PROCESSED_DIR / "monthly_sales.csv", index=False)
    return monthly


def build_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    orders = (
        df.groupby("InvoiceNo")
        .agg(
            OrderDate=("InvoiceDate", "min"),
            CustomerID=("CustomerID", "first"),
            Country=("Country", "first"),
            Region=("Region", "first"),
            OrderRevenue=("SalesAmount", "sum"),
            OrderProfit=("Profit", "sum"),
            Units=("Quantity", "sum"),
            UniqueProducts=("StockCode", "nunique"),
        )
        .reset_index()
        .sort_values("OrderRevenue", ascending=False)
    )

    top_products = (
        df.groupby(["StockCode", "Description", "Category"])
        .agg(
            Revenue=("SalesAmount", "sum"),
            Profit=("Profit", "sum"),
            Units=("Quantity", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    country_performance = (
        df.groupby(["Country", "Region"])
        .agg(
            Revenue=("SalesAmount", "sum"),
            Profit=("Profit", "sum"),
            Customers=("CustomerID", "nunique"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    category_performance = (
        df.groupby("Category")
        .agg(
            Revenue=("SalesAmount", "sum"),
            Profit=("Profit", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    top_customers = (
        df.groupby(["CustomerID", "Country", "Region"])
        .agg(
            Revenue=("SalesAmount", "sum"),
            Profit=("Profit", "sum"),
            Orders=("InvoiceNo", "nunique"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    tables = {
        "order_summary": orders,
        "top_products": top_products,
        "country_performance": country_performance,
        "category_performance": category_performance,
        "top_customers": top_customers,
    }

    for name, table in tables.items():
        table.to_csv(PROCESSED_DIR / f"{name}.csv", index=False)
    return tables


def assign_segment_labels(rfm: pd.DataFrame, cluster_profiles: pd.DataFrame) -> pd.Series:
    ordered = cluster_profiles.sort_values(
        ["Monetary", "Frequency", "Recency"], ascending=[False, False, True]
    ).reset_index(drop=True)
    labels = ["Champions", "Loyal", "Occasional", "At Risk"]
    mapping = {ordered.loc[idx, "Cluster"]: labels[idx] for idx in range(len(ordered))}
    return rfm["Cluster"].map(mapping)


def build_rfm(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("SalesAmount", "sum"),
        )
        .reset_index()
    )

    scaler = StandardScaler()
    scaled = scaler.fit_transform(rfm[["Recency", "Frequency", "Monetary"]])

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=20)
    rfm["Cluster"] = kmeans.fit_predict(scaled)

    cluster_profiles = (
        rfm.groupby("Cluster")[["Recency", "Frequency", "Monetary"]]
        .mean()
        .round(2)
        .reset_index()
    )
    ordered_profiles = cluster_profiles.sort_values(
        ["Monetary", "Frequency", "Recency"], ascending=[False, False, True]
    ).reset_index(drop=True)
    segment_map = {
        ordered_profiles.loc[idx, "Cluster"]: label
        for idx, label in enumerate(["Champions", "Loyal", "Occasional", "At Risk"])
    }
    rfm["Segment"] = rfm["Cluster"].map(segment_map)
    rfm["RecommendedAction"] = rfm["Segment"].map(SEGMENT_ACTIONS)
    cluster_profiles["Segment"] = cluster_profiles["Cluster"].map(segment_map)
    cluster_profiles["RecommendedAction"] = cluster_profiles["Segment"].map(SEGMENT_ACTIONS)

    rfm.to_csv(PROCESSED_DIR / "rfm_segments.csv", index=False)
    cluster_profiles.to_csv(PROCESSED_DIR / "rfm_cluster_profiles.csv", index=False)
    return rfm, cluster_profiles


def run_arima_forecast(monthly: pd.DataFrame, steps: int = 6) -> tuple[pd.DataFrame, dict[str, float]]:
    series = monthly.set_index("InvoiceDate")["Revenue"].asfreq("ME")
    raw_adf_pvalue = float(adfuller(series)[1])
    differenced_series = series.diff().dropna()
    diff_adf_pvalue = float(adfuller(differenced_series)[1])

    warnings.filterwarnings("ignore")
    model = ARIMA(series, order=(1, 1, 1))
    fitted = model.fit()
    forecast_result = fitted.get_forecast(steps=steps)
    frame = forecast_result.summary_frame(alpha=0.05).rename(
        columns={
            "mean": "ForecastSales",
            "mean_ci_lower": "LowerCI",
            "mean_ci_upper": "UpperCI",
        }
    )
    frame = frame.rename_axis("InvoiceDate").reset_index()
    frame["MonthLabel"] = frame["InvoiceDate"].dt.strftime("%b %Y")
    frame.to_csv(PROCESSED_DIR / "sales_forecast.csv", index=False)

    diagnostics = {
        "arima_order": "(1,1,1)",
        "aic": round(float(fitted.aic), 2),
        "bic": round(float(fitted.bic), 2),
        "raw_series_adf_pvalue": round(raw_adf_pvalue, 4),
        "differenced_series_adf_pvalue": round(diff_adf_pvalue, 4),
    }
    with open(PROCESSED_DIR / "forecast_diagnostics.json", "w", encoding="utf-8") as handle:
        json.dump(diagnostics, handle, indent=2)
    return frame, diagnostics


def save_kpi_summary(
    df: pd.DataFrame,
    rfm: pd.DataFrame,
    forecast: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
) -> dict[str, float | str]:
    top_region_row = summary_tables["country_performance"].iloc[0]
    summary = {
        "total_revenue": round(float(df["SalesAmount"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
        "customer_count": int(df["CustomerID"].nunique()),
        "order_count": int(df["InvoiceNo"].nunique()),
        "average_order_value": round(float(df.groupby("InvoiceNo")["SalesAmount"].sum().mean()), 2),
        "champion_customers": int((rfm["Segment"] == "Champions").sum()),
        "forecast_next_6m_sales": round(float(forecast["ForecastSales"].sum()), 2),
        "top_region": str(top_region_row["Region"]),
        "top_country": str(top_region_row["Country"]),
    }
    with open(PROCESSED_DIR / "kpi_summary.json", "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    return summary


def build_visuals(
    monthly: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
    rfm: pd.DataFrame,
    forecast: pd.DataFrame,
) -> None:
    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly, x="InvoiceDate", y="Revenue", marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "monthly_revenue_trend.png", dpi=200)
    plt.close()

    plt.figure(figsize=(10, 6))
    region_sales = summary_tables["country_performance"].groupby("Region", as_index=False)["Revenue"].sum()
    sns.barplot(
        data=region_sales.sort_values("Revenue", ascending=False),
        x="Revenue",
        y="Region",
        hue="Region",
        palette="Blues_r",
        legend=False,
    )
    plt.title("Revenue by Region")
    plt.xlabel("Revenue")
    plt.ylabel("Region")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "revenue_by_region.png", dpi=200)
    plt.close()

    plt.figure(figsize=(10, 6))
    category_profit = summary_tables["category_performance"].sort_values("Profit", ascending=False)
    sns.barplot(
        data=category_profit,
        x="Profit",
        y="Category",
        hue="Category",
        palette="Greens_r",
        legend=False,
    )
    plt.title("Profit by Category")
    plt.xlabel("Profit")
    plt.ylabel("Category")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "profit_by_category.png", dpi=200)
    plt.close()

    plt.figure(figsize=(9, 6))
    segment_counts = rfm["Segment"].value_counts().reset_index()
    segment_counts.columns = ["Segment", "Customers"]
    sns.barplot(
        data=segment_counts,
        x="Segment",
        y="Customers",
        hue="Segment",
        palette="Set2",
        legend=False,
    )
    plt.title("Customer Segments")
    plt.xlabel("Segment")
    plt.ylabel("Customers")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "customer_segments.png", dpi=200)
    plt.close()

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly, x="InvoiceDate", y="Revenue", label="Historical", marker="o")
    sns.lineplot(data=forecast, x="InvoiceDate", y="ForecastSales", label="ARIMA Forecast", marker="o")
    plt.fill_between(
        forecast["InvoiceDate"],
        forecast["LowerCI"],
        forecast["UpperCI"],
        alpha=0.15,
        color="#E08E45",
        label="95% Confidence Interval",
    )
    plt.title("ARIMA Sales Forecast for the Next 6 Months")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "sales_forecast.png", dpi=200)
    plt.close()


def build_executive_summary(
    monthly: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
    rfm: pd.DataFrame,
    forecast: pd.DataFrame,
    summary: dict[str, float | str],
    diagnostics: dict[str, float],
) -> None:
    top_category = summary_tables["category_performance"].iloc[0]["Category"]
    top_customer = int(summary_tables["top_customers"].iloc[0]["CustomerID"])
    best_month = monthly.sort_values("Revenue", ascending=False).iloc[0]["InvoiceDate"]
    champion_share = (
        rfm.loc[rfm["Segment"] == "Champions", "Monetary"].sum() / rfm["Monetary"].sum()
    )

    report = f"""# Executive Summary

## KPI Snapshot

- Total revenue: {summary['total_revenue']:,.2f}
- Total profit: {summary['total_profit']:,.2f}
- Customers: {summary['customer_count']}
- Orders: {summary['order_count']}
- Average order value: {summary['average_order_value']:,.2f}
- Forecasted revenue for next 6 months: {summary['forecast_next_6m_sales']:,.2f}

## Key Findings

- The strongest revenue region is **{summary['top_region']}**, with **{summary['top_country']}** leading at the country level.
- The most profitable category is **{top_category}**, indicating the best balance of pricing power and margin.
- Customer **{top_customer}** is the highest-value account in the dataset by cumulative revenue.
- The best historical month was **{pd.Timestamp(best_month).strftime('%B %Y')}**, confirming strong seasonality that should inform inventory and promotions.
- Champion customers contribute **{champion_share:.1%}** of total customer monetary value, showing the value of retention-led marketing.

## Forecasting Notes

- Forecast model: **ARIMA {diagnostics['arima_order']}**
- AIC: **{diagnostics['aic']}**
- BIC: **{diagnostics['bic']}**
- Raw monthly series ADF p-value: **{diagnostics['raw_series_adf_pvalue']}**
- Differenced series ADF p-value: **{diagnostics['differenced_series_adf_pvalue']}**

## Recommendations

- Prioritize CRM campaigns for `Champions` and `Loyal` customers to protect repeat revenue.
- Launch reactivation offers for `At Risk` customers before peak seasonal periods.
- Increase inventory buffers and marketing spend ahead of Q4, when demand is strongest.
- Expand high-margin categories and analyze why they outperform lower-margin groups.
- Refresh the ARIMA forecast monthly with the latest actuals for planning accuracy.
"""
    report_path = REPORTS_DIR / "executive_summary.md"
    report_path.write_text(report, encoding="utf-8")


def export_excel_workbook(
    cleaned: pd.DataFrame,
    monthly: pd.DataFrame,
    rfm: pd.DataFrame,
    cluster_profiles: pd.DataFrame,
    forecast: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
) -> None:
    workbook_path = EXCEL_DIR / "retail_analytics_workbook.xlsx"
    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        cleaned.head(5000).to_excel(writer, sheet_name="TransactionsSample", index=False)
        monthly.to_excel(writer, sheet_name="MonthlySales", index=False)
        rfm.to_excel(writer, sheet_name="RFMSegments", index=False)
        cluster_profiles.to_excel(writer, sheet_name="ClusterProfiles", index=False)
        forecast.to_excel(writer, sheet_name="Forecast", index=False)
        summary_tables["top_products"].head(100).to_excel(writer, sheet_name="TopProducts", index=False)
        summary_tables["top_customers"].head(100).to_excel(writer, sheet_name="TopCustomers", index=False)
        summary_tables["country_performance"].to_excel(writer, sheet_name="CountryPerformance", index=False)


def export_sqlite_database(
    cleaned: pd.DataFrame,
    monthly: pd.DataFrame,
    rfm: pd.DataFrame,
    cluster_profiles: pd.DataFrame,
    forecast: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
) -> None:
    database_path = SQLITE_DIR / "retail_analytics.db"
    with sqlite3.connect(database_path) as connection:
        cleaned.to_sql("clean_transactions", connection, if_exists="replace", index=False)
        monthly.to_sql("monthly_sales", connection, if_exists="replace", index=False)
        rfm.to_sql("rfm_segments", connection, if_exists="replace", index=False)
        cluster_profiles.to_sql("rfm_cluster_profiles", connection, if_exists="replace", index=False)
        forecast.to_sql("sales_forecast", connection, if_exists="replace", index=False)
        for name, table in summary_tables.items():
            table.to_sql(name, connection, if_exists="replace", index=False)


def sync_site_assets() -> None:
    shutil.copy2(PROCESSED_DIR / "kpi_summary.json", SITE_ASSETS_DIR / "kpi_summary.json")
    shutil.copy2(REPORTS_DIR / "executive_summary.md", SITE_ASSETS_DIR / "reports" / "executive_summary.md")
    for chart_name in [
        "monthly_revenue_trend.png",
        "revenue_by_region.png",
        "profit_by_category.png",
        "customer_segments.png",
        "sales_forecast.png",
    ]:
        shutil.copy2(FIGURES_DIR / chart_name, SITE_ASSETS_DIR / "figures" / chart_name)


def main() -> None:
    ensure_dirs()
    raw = load_data()
    cleaned = clean_data(raw)
    monthly = build_monthly_sales(cleaned)
    summary_tables = build_summary_tables(cleaned)
    rfm, cluster_profiles = build_rfm(cleaned)
    forecast, diagnostics = run_arima_forecast(monthly)
    summary = save_kpi_summary(cleaned, rfm, forecast, summary_tables)
    build_visuals(monthly, summary_tables, rfm, forecast)
    build_executive_summary(monthly, summary_tables, rfm, forecast, summary, diagnostics)
    export_excel_workbook(cleaned, monthly, rfm, cluster_profiles, forecast, summary_tables)
    export_sqlite_database(cleaned, monthly, rfm, cluster_profiles, forecast, summary_tables)
    sync_site_assets()
    print("Analysis complete.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
