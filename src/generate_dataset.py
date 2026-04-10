from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"


def ensure_dirs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)


def build_customers(rng: np.random.Generator, count: int = 1200) -> pd.DataFrame:
    countries = {
        "Germany": ("DACH", 0.16),
        "United Kingdom": ("UK", 0.34),
        "France": ("Western Europe", 0.12),
        "Netherlands": ("Benelux", 0.08),
        "Spain": ("Southern Europe", 0.07),
        "Italy": ("Southern Europe", 0.06),
        "Sweden": ("Nordics", 0.05),
        "Belgium": ("Benelux", 0.04),
        "Ireland": ("UK", 0.04),
        "Poland": ("Central Europe", 0.04),
    }
    country_names = list(countries.keys())
    country_probs = [countries[name][1] for name in country_names]

    segments = ["High Value", "Regular", "Occasional", "At Risk"]
    segment_probs = [0.14, 0.42, 0.29, 0.15]

    data = []
    for customer_id in range(10001, 10001 + count):
        country = rng.choice(country_names, p=country_probs)
        region = countries[country][0]
        segment = rng.choice(segments, p=segment_probs)
        data.append(
            {
                "CustomerID": customer_id,
                "Country": country,
                "Region": region,
                "CustomerProfile": segment,
            }
        )
    return pd.DataFrame(data)


def build_products() -> pd.DataFrame:
    rows = [
        ("ELEC-001", "Wireless Mouse", "Electronics", 18.0, 0.32),
        ("ELEC-002", "Bluetooth Headphones", "Electronics", 55.0, 0.36),
        ("ELEC-003", "Portable Speaker", "Electronics", 42.0, 0.30),
        ("HOME-001", "Ceramic Vase", "Home", 22.0, 0.38),
        ("HOME-002", "Scented Candle Set", "Home", 16.0, 0.41),
        ("HOME-003", "Wall Clock", "Home", 28.0, 0.34),
        ("FASH-001", "Cotton T-Shirt", "Fashion", 14.0, 0.44),
        ("FASH-002", "Denim Jacket", "Fashion", 48.0, 0.39),
        ("FASH-003", "Running Shoes", "Fashion", 62.0, 0.33),
        ("BEAU-001", "Skincare Kit", "Beauty", 34.0, 0.46),
        ("BEAU-002", "Perfume Spray", "Beauty", 46.0, 0.42),
        ("FOOD-001", "Organic Coffee Beans", "Grocery", 12.0, 0.27),
        ("FOOD-002", "Premium Tea Box", "Grocery", 10.0, 0.29),
        ("OFFC-001", "Notebook Pack", "Office", 9.0, 0.31),
        ("OFFC-002", "Desk Organizer", "Office", 19.0, 0.35),
    ]
    return pd.DataFrame(
        rows,
        columns=["StockCode", "Description", "Category", "UnitPrice", "MarginRate"],
    )


def seasonal_factor(month: int) -> float:
    month_factors = {
        1: 0.92,
        2: 0.95,
        3: 0.98,
        4: 1.01,
        5: 1.03,
        6: 1.06,
        7: 1.00,
        8: 0.97,
        9: 1.04,
        10: 1.10,
        11: 1.22,
        12: 1.38,
    }
    return month_factors[month]


def customer_order_lambda(profile: str) -> float:
    return {
        "High Value": 3.8,
        "Regular": 2.1,
        "Occasional": 0.9,
        "At Risk": 0.6,
    }[profile]


def build_transactions() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    customers = build_customers(rng)
    products = build_products()

    months = pd.date_range("2023-01-01", "2025-12-01", freq="MS")
    invoice_counter = 200000
    rows = []

    for month_idx, month_start in enumerate(months):
        month_end = month_start + pd.offsets.MonthEnd(1)
        active_ratio = 0.72 + (0.01 * (month_idx / max(len(months) - 1, 1)))
        active_customers = customers.sample(
            frac=min(active_ratio, 0.9),
            random_state=int(month_start.strftime("%Y%m")),
        )

        for customer in active_customers.itertuples(index=False):
            lam = customer_order_lambda(customer.CustomerProfile) * seasonal_factor(month_start.month)
            order_count = max(0, rng.poisson(lam=lam))
            if order_count == 0:
                continue

            for _ in range(order_count):
                invoice_counter += 1
                order_date = month_start + pd.Timedelta(days=int(rng.integers(0, month_end.day)))
                item_count = int(rng.integers(1, 5))
                chosen_products = products.sample(
                    n=item_count,
                    replace=True,
                    random_state=int(rng.integers(0, 1_000_000)),
                )

                for product in chosen_products.itertuples(index=False):
                    quantity = int(rng.integers(1, 6))
                    price_noise = float(rng.normal(1.0, 0.05))
                    unit_price = round(max(product.UnitPrice * price_noise, product.UnitPrice * 0.75), 2)
                    gross_sales = quantity * unit_price
                    unit_cost = round(unit_price * (1 - product.MarginRate), 2)
                    profit = round((unit_price - unit_cost) * quantity, 2)

                    cancellation_flag = rng.random() < 0.015
                    missing_customer_flag = rng.random() < 0.01

                    rows.append(
                        {
                            "InvoiceNo": f"INV-{invoice_counter}",
                            "StockCode": product.StockCode,
                            "Description": product.Description,
                            "Category": product.Category,
                            "Quantity": -quantity if cancellation_flag else quantity,
                            "InvoiceDate": order_date + pd.Timedelta(hours=int(rng.integers(8, 21))),
                            "UnitPrice": unit_price,
                            "UnitCost": unit_cost,
                            "SalesAmount": round(gross_sales, 2),
                            "Profit": -profit if cancellation_flag else profit,
                            "CustomerID": np.nan if missing_customer_flag else customer.CustomerID,
                            "Country": customer.Country,
                            "Region": customer.Region,
                            "CustomerProfile": customer.CustomerProfile,
                            "IsCancellation": cancellation_flag,
                        }
                    )

    df = pd.DataFrame(rows).sort_values("InvoiceDate").reset_index(drop=True)
    return df


def main() -> None:
    ensure_dirs()
    df = build_transactions()
    output_path = RAW_DIR / "retail_transactions.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df):,} transactions -> {output_path}")


if __name__ == "__main__":
    main()
