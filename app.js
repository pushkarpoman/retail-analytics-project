const numberFormat = new Intl.NumberFormat("en-US");
const moneyFormat = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const kpiGrid = document.getElementById("kpi-grid");

const labelMap = {
  total_revenue: "Total Revenue",
  total_profit: "Total Profit",
  customer_count: "Customers",
  order_count: "Orders",
  average_order_value: "Average Order Value",
  champion_customers: "Champion Customers",
  forecast_next_6m_sales: "Forecast Next 6 Months",
};

const currencyKeys = new Set([
  "total_revenue",
  "total_profit",
  "average_order_value",
  "forecast_next_6m_sales",
]);

function formatValue(key, value) {
  if (currencyKeys.has(key)) return moneyFormat.format(value);
  return numberFormat.format(value);
}

async function loadKpis() {
  try {
    const response = await fetch("data/processed/kpi_summary.json");
    const data = await response.json();
    const orderedKeys = [
      "total_revenue",
      "total_profit",
      "customer_count",
      "order_count",
      "average_order_value",
      "champion_customers",
      "forecast_next_6m_sales",
    ];

    orderedKeys.forEach((key) => {
      const card = document.createElement("article");
      card.className = "kpi-card";
      card.innerHTML = `
        <div class="kpi-label">${labelMap[key] ?? key}</div>
        <div class="kpi-value">${formatValue(key, data[key])}</div>
      `;
      kpiGrid.appendChild(card);
    });
  } catch (error) {
    kpiGrid.innerHTML = `
      <article class="kpi-card">
        <div class="kpi-label">KPI Summary</div>
        <div class="kpi-value">Unavailable</div>
      </article>
    `;
  }
}

loadKpis();
