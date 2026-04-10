from __future__ import annotations

import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(BASE_DIR / "outputs" / ".matplotlib"))
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler


RAW_PATH = BASE_DIR / "data" / "raw" / "retail_transactions.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIGURES_DIR = BASE_DIR / "outputs" / "figures"
REPORTS_DIR = BASE_DIR / "outputs" / "reports"


def ensure_dirs() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def load_data() -> pd.DataFrame:
    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {RAW_PATH}. Run src/generate_dataset.py first."
        )
    df = pd.read_csv(RAW_PATH, parse_dates=["InvoiceDate"])
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned = cleaned.dropna(subset=["CustomerID"])
    cleaned = cleaned[cleaned["Quantity"] > 0]
    cleaned = cleaned[cleaned["UnitPrice"] > 0]
    cleaned["CustomerID"] = cleaned["CustomerID"].astype(int)
    cleaned["SalesAmount"] = cleaned["Quantity"] * cleaned["UnitPrice"]
    cleaned["Profit"] = cleaned["Quantity"] * (cleaned["UnitPrice"] - cleaned["UnitCost"])
    cleaned["Year"] = cleaned["InvoiceDate"].dt.year
    cleaned["Month"] = cleaned["InvoiceDate"].dt.month
    cleaned["MonthName"] = cleaned["InvoiceDate"].dt.strftime("%b")
    cleaned["Quarter"] = cleaned["InvoiceDate"].dt.to_period("Q").astype(str)
    cleaned["OrderDate"] = cleaned["InvoiceDate"].dt.date
    cleaned["AOVBasket"] = cleaned.groupby("InvoiceNo")["SalesAmount"].transform("sum")
    cleaned.to_csv(PROCESSED_DIR / "clean_retail_transactions.csv", index=False)
    return cleaned


def build_monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.set_index("InvoiceDate")
        .resample("ME")[["SalesAmount", "Profit"]]
        .sum()
        .reset_index()
    )
    monthly["PeriodIndex"] = np.arange(len(monthly))
    monthly["Month"] = monthly["InvoiceDate"].dt.month
    monthly.to_csv(PROCESSED_DIR / "monthly_sales.csv", index=False)
    return monthly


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
    rfm["Segment"] = assign_segment_labels(rfm, cluster_profiles)

    rfm.to_csv(PROCESSED_DIR / "rfm_segments.csv", index=False)
    cluster_profiles.to_csv(PROCESSED_DIR / "rfm_cluster_profiles.csv", index=False)
    return rfm, cluster_profiles


def forecast_sales(monthly: pd.DataFrame, steps: int = 6) -> pd.DataFrame:
    model_df = monthly.copy()
    month_dummies = pd.get_dummies(model_df["Month"].astype(str), prefix="m", dtype=int)
    X = pd.concat([model_df[["PeriodIndex"]], month_dummies], axis=1)
    y = model_df["SalesAmount"]

    model = LinearRegression()
    model.fit(X, y)

    future_dates = pd.date_range(
        model_df["InvoiceDate"].max() + pd.offsets.MonthEnd(1), periods=steps, freq="ME"
    )
    future = pd.DataFrame({"InvoiceDate": future_dates})
    future["PeriodIndex"] = np.arange(len(model_df), len(model_df) + steps)
    future["Month"] = future["InvoiceDate"].dt.month
    future_dummies = pd.get_dummies(future["Month"].astype(str), prefix="m", dtype=int)
    future_X = pd.concat([future[["PeriodIndex"]], future_dummies], axis=1)
    future_X = future_X.reindex(columns=X.columns, fill_value=0)
    future["ForecastSales"] = model.predict(future_X).round(2)
    future.to_csv(PROCESSED_DIR / "sales_forecast.csv", index=False)
    return future


def save_kpi_summary(df: pd.DataFrame, rfm: pd.DataFrame, forecast: pd.DataFrame) -> dict[str, float]:
    summary = {
        "total_revenue": round(float(df["SalesAmount"].sum()), 2),
        "total_profit": round(float(df["Profit"].sum()), 2),
        "customer_count": int(df["CustomerID"].nunique()),
        "order_count": int(df["InvoiceNo"].nunique()),
        "average_order_value": round(float(df.groupby("InvoiceNo")["SalesAmount"].sum().mean()), 2),
        "champion_customers": int((rfm["Segment"] == "Champions").sum()),
        "forecast_next_6m_sales": round(float(forecast["ForecastSales"].sum()), 2),
    }
    with open(PROCESSED_DIR / "kpi_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def build_visuals(df: pd.DataFrame, monthly: pd.DataFrame, rfm: pd.DataFrame, forecast: pd.DataFrame) -> None:
    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly, x="InvoiceDate", y="SalesAmount", marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "monthly_revenue_trend.png", dpi=200)
    plt.close()

    region_sales = (
        df.groupby("Region")["SalesAmount"].sum().sort_values(ascending=False).reset_index()
    )
    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=region_sales,
        x="SalesAmount",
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

    category_profit = (
        df.groupby("Category")["Profit"].sum().sort_values(ascending=False).reset_index()
    )
    plt.figure(figsize=(10, 6))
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

    segment_counts = rfm["Segment"].value_counts().reset_index()
    segment_counts.columns = ["Segment", "Customers"]
    plt.figure(figsize=(9, 6))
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
    sns.lineplot(data=monthly, x="InvoiceDate", y="SalesAmount", label="Historical", marker="o")
    sns.lineplot(data=forecast, x="InvoiceDate", y="ForecastSales", label="Forecast", marker="o")
    plt.title("Sales Forecast for the Next 6 Months")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "sales_forecast.png", dpi=200)
    plt.close()


def build_executive_summary(
    df: pd.DataFrame,
    monthly: pd.DataFrame,
    rfm: pd.DataFrame,
    forecast: pd.DataFrame,
    summary: dict[str, float],
) -> None:
    top_region = df.groupby("Region")["SalesAmount"].sum().idxmax()
    top_category = df.groupby("Category")["Profit"].sum().idxmax()
    top_customer = (
        df.groupby("CustomerID")["SalesAmount"].sum().sort_values(ascending=False).index[0]
    )
    best_month = monthly.sort_values("SalesAmount", ascending=False).iloc[0]["InvoiceDate"]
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

- The strongest revenue region is **{top_region}**, making it the most important geography for commercial focus.
- The most profitable category is **{top_category}**, indicating the best balance of pricing power and margin.
- Customer **{top_customer}** is the highest-value account in the dataset by cumulative revenue.
- The best historical month was **{pd.Timestamp(best_month).strftime('%B %Y')}**, confirming strong seasonality that should inform inventory and promotions.
- Champion customers contribute **{champion_share:.1%}** of total customer monetary value, showing the value of retention-led marketing.

## Recommendations

- Prioritize CRM campaigns for `Champions` and `Loyal` customers to protect repeat revenue.
- Launch reactivation offers for `At Risk` customers before peak seasonal periods.
- Increase inventory buffers and marketing spend ahead of Q4, when demand is strongest.
- Expand high-margin categories and analyze why they outperform lower-margin groups.
- Use the 6-month forecast as a baseline demand plan and update it monthly with new actuals.
"""
    report_path = REPORTS_DIR / "executive_summary.md"
    report_path.write_text(report, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    raw = load_data()
    cleaned = clean_data(raw)
    monthly = build_monthly_sales(cleaned)
    rfm, _ = build_rfm(cleaned)
    forecast = forecast_sales(monthly)
    summary = save_kpi_summary(cleaned, rfm, forecast)
    build_visuals(cleaned, monthly, rfm, forecast)
    build_executive_summary(cleaned, monthly, rfm, forecast, summary)
    print("Analysis complete.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
