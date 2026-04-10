from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

st.set_page_config(
    page_title="Retail Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data() -> dict[str, pd.DataFrame | dict]:
    with open(PROCESSED_DIR / "kpi_summary.json", "r", encoding="utf-8") as handle:
        kpis = json.load(handle)

    return {
        "kpis": kpis,
        "transactions": pd.read_csv(PROCESSED_DIR / "clean_retail_transactions.csv", parse_dates=["InvoiceDate"]),
        "monthly": pd.read_csv(PROCESSED_DIR / "monthly_sales.csv", parse_dates=["InvoiceDate"]),
        "forecast": pd.read_csv(PROCESSED_DIR / "sales_forecast.csv", parse_dates=["InvoiceDate"]),
        "rfm": pd.read_csv(PROCESSED_DIR / "rfm_segments.csv"),
        "clusters": pd.read_csv(PROCESSED_DIR / "rfm_cluster_profiles.csv"),
        "products": pd.read_csv(PROCESSED_DIR / "top_products.csv"),
        "customers": pd.read_csv(PROCESSED_DIR / "top_customers.csv"),
        "countries": pd.read_csv(PROCESSED_DIR / "country_performance.csv"),
        "categories": pd.read_csv(PROCESSED_DIR / "category_performance.csv"),
    }


def metric_card(column, label: str, value: str) -> None:
    column.markdown(
        f"""
        <div style="padding:1rem 1.1rem;border-radius:18px;background:#fff7ef;border:1px solid #f1dcc5;">
            <div style="font-size:0.8rem;text-transform:uppercase;letter-spacing:0.08em;color:#5d6b78;">{label}</div>
            <div style="font-size:1.8rem;font-weight:700;color:#0e5a5a;padding-top:0.4rem;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


data = load_data()
transactions = data["transactions"]
monthly = data["monthly"]
forecast = data["forecast"]
rfm = data["rfm"]
countries = data["countries"]
categories = data["categories"]
products = data["products"]
customers = data["customers"]
kpis = data["kpis"]

st.title("End-to-End Retail Analytics Dashboard")
st.caption("SQL + Python + ARIMA + K-Means + Plotly + Streamlit")

with st.sidebar:
    st.header("Filters")
    selected_regions = st.multiselect(
        "Region",
        sorted(transactions["Region"].dropna().unique().tolist()),
        default=sorted(transactions["Region"].dropna().unique().tolist()),
    )
    selected_categories = st.multiselect(
        "Category",
        sorted(transactions["Category"].dropna().unique().tolist()),
        default=sorted(transactions["Category"].dropna().unique().tolist()),
    )
    selected_years = st.multiselect(
        "Year",
        sorted(transactions["Year"].dropna().unique().tolist()),
        default=sorted(transactions["Year"].dropna().unique().tolist()),
    )

filtered = transactions[
    transactions["Region"].isin(selected_regions)
    & transactions["Category"].isin(selected_categories)
    & transactions["Year"].isin(selected_years)
].copy()

filtered_monthly = (
    filtered.set_index("InvoiceDate")
    .resample("ME")[["SalesAmount", "Profit"]]
    .sum()
    .reset_index()
    .rename(columns={"SalesAmount": "Revenue"})
)

col1, col2, col3, col4 = st.columns(4)
metric_card(col1, "Revenue", f"${filtered['SalesAmount'].sum():,.0f}")
metric_card(col2, "Profit", f"${filtered['Profit'].sum():,.0f}")
metric_card(col3, "Customers", f"{filtered['CustomerID'].nunique():,}")
metric_card(col4, "Orders", f"{filtered['InvoiceNo'].nunique():,}")

st.markdown("---")

left, right = st.columns((1.6, 1))
with left:
    trend_fig = go.Figure()
    trend_fig.add_trace(
        go.Scatter(
            x=filtered_monthly["InvoiceDate"],
            y=filtered_monthly["Revenue"],
            mode="lines+markers",
            name="Historical Revenue",
            line=dict(color="#0e5a5a", width=3),
        )
    )
    trend_fig.add_trace(
        go.Scatter(
            x=forecast["InvoiceDate"],
            y=forecast["ForecastSales"],
            mode="lines+markers",
            name="ARIMA Forecast",
            line=dict(color="#e08e45", width=3, dash="dash"),
        )
    )
    trend_fig.update_layout(
        title="Monthly Revenue and 6-Month ARIMA Forecast",
        template="plotly_white",
        height=420,
    )
    st.plotly_chart(trend_fig, use_container_width=True)

with right:
    region_fig = px.bar(
        filtered.groupby("Region", as_index=False)["SalesAmount"].sum().sort_values("SalesAmount", ascending=False),
        x="SalesAmount",
        y="Region",
        color="Region",
        title="Revenue by Region",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    region_fig.update_layout(template="plotly_white", height=420, showlegend=False)
    st.plotly_chart(region_fig, use_container_width=True)

mid_left, mid_right = st.columns(2)
with mid_left:
    category_fig = px.bar(
        filtered.groupby("Category", as_index=False)["Profit"].sum().sort_values("Profit", ascending=False),
        x="Category",
        y="Profit",
        color="Category",
        title="Profit by Category",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    category_fig.update_layout(template="plotly_white", height=400, showlegend=False)
    st.plotly_chart(category_fig, use_container_width=True)

with mid_right:
    rfm_fig = px.scatter(
        rfm,
        x="Frequency",
        y="Monetary",
        color="Segment",
        size="Recency",
        hover_data=["CustomerID", "RecommendedAction"],
        title="Customer Segmentation: Frequency vs Monetary",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    rfm_fig.update_layout(template="plotly_white", height=400)
    st.plotly_chart(rfm_fig, use_container_width=True)

bottom_left, bottom_right = st.columns(2)
with bottom_left:
    st.subheader("Top Products")
    st.dataframe(products.head(10), use_container_width=True)

with bottom_right:
    st.subheader("Top Customers")
    st.dataframe(customers.head(10), use_container_width=True)

st.markdown("---")
st.subheader("Business Notes")
st.write(
    f"""
    The current processed dataset shows **{kpis['top_region']}** as the strongest region and forecasts
    **${kpis['forecast_next_6m_sales']:,.0f}** in revenue over the next six months.
    Use the `At Risk` and `Occasional` segments for reactivation campaigns and the `Champions`
    group for loyalty and cross-sell strategies.
    """
)
