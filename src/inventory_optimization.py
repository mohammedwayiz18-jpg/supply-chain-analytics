import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/final_supply_chain.csv"

REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

SIMULATED = ROOT / "data/simulated"

REPORTS.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)
SIMULATED.mkdir(parents=True, exist_ok=True)

# Scenario assumptions

LEAD_TIME_DAYS = 7
SERVICE_LEVEL = 0.95
Z_SCORE = 1.645
REVIEW_PERIOD_DAYS = 7


def run_inventory_optimization():

    print("Starting inventory optimization...")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    df["order_date_dateorders"] = pd.to_datetime(
        df["order_date_dateorders"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "order_date_dateorders",
            "product_card_id"
        ]
    )

    df = df[
        df["delivery_status"] != "Shipping canceled"
    ].copy()

    df["order_date"] = (
        df["order_date_dateorders"].dt.normalize()
    )

    # Use the most recent 90 complete historical days

    end_date = df["order_date"].max() - pd.Timedelta(days=1)

    start_date = end_date - pd.Timedelta(days=89)

    recent = df[
        df["order_date"].between(start_date, end_date)
    ]

    if recent.empty:
        raise ValueError("No recent demand records found.")

    # Product-level business performance

    products = (
        recent.groupby("product_card_id")
        .agg(
            product_name=("product_name", "first"),
            category_name=("category_name", "first"),
            total_units=("order_item_quantity", "sum"),
            revenue=("sales_per_customer", "sum"),
            profit=("benefit_per_order", "sum")
        )
        .reset_index()
        .rename(columns={
            "product_card_id": "product_id"
        })
    )

    # ABC classification using revenue contribution

    products = products.sort_values(
        "revenue",
        ascending=False
    ).reset_index(drop=True)

    revenue_total = products["revenue"].sum()

    if revenue_total <= 0 or (products["revenue"] < 0).any():
        raise ValueError(
            "Review revenue values before ABC classification."
        )

    products["revenue_share_pct"] = (
        products["revenue"] / revenue_total * 100
    )

    products["cumulative_revenue_pct"] = (
        products["revenue_share_pct"].cumsum()
    )

    previous_share = (
        products["cumulative_revenue_pct"]
        - products["revenue_share_pct"]
    )

    products["abc_class"] = np.select(
        [
            previous_share < 80,
            previous_share < 95
        ],
        ["A", "B"],
        default="C"
    )

    # Calculate daily product demand
    # Include zero-demand days

    all_dates = pd.date_range(
        start_date,
        end_date,
        freq="D"
    )

    daily = recent.pivot_table(
        index="order_date",
        columns="product_card_id",
        values="order_item_quantity",
        aggfunc="sum",
        fill_value=0
    )

    daily = daily.reindex(
        all_dates,
        fill_value=0
    )

    demand_stats = pd.DataFrame({
        "product_id": daily.columns,
        "avg_daily_demand": daily.mean().values,
        "daily_demand_std": daily.std().values
    })

    products = products.merge(
        demand_stats,
        on="product_id",
        how="left"
    )

    # Safety stock

    products["safety_stock"] = np.ceil(
        Z_SCORE
        * products["daily_demand_std"]
        * np.sqrt(LEAD_TIME_DAYS)
    ).astype(int)

    # Reorder point

    products["reorder_point"] = np.ceil(
        products["avg_daily_demand"]
        * LEAD_TIME_DAYS
        + products["safety_stock"]
    ).astype(int)

    # Target inventory level

    products["target_stock"] = np.ceil(
        products["avg_daily_demand"]
        * (LEAD_TIME_DAYS + REVIEW_PERIOD_DAYS)
        + products["safety_stock"]
    ).astype(int)

    # Simulate current inventory
    # These are NOT actual stock levels

    rng = np.random.default_rng(42)

    products["simulated_current_stock"] = np.floor(
        products["target_stock"]
        * rng.uniform(0.2, 1.8, len(products))
    ).astype(int)

    products["inventory_status"] = np.select(
        [
            products["simulated_current_stock"]
            <= products["reorder_point"],

            products["simulated_current_stock"]
            > products["target_stock"]
        ],
        [
            "Reorder Required",
            "Excess Stock"
        ],
        default="Healthy Stock"
    )

    # Recommended replenishment quantity

    products["recommended_order_quantity"] = np.where(
        products["inventory_status"] == "Reorder Required",

        np.maximum(
            products["target_stock"]
            - products["simulated_current_stock"],
            0
        ),

        0
    )

    # Document scenario assumptions

    products["lead_time_days"] = LEAD_TIME_DAYS
    products["target_service_level"] = SERVICE_LEVEL
    products["review_period_days"] = REVIEW_PERIOD_DAYS
    products["inventory_data_type"] = "Simulated"

    products["demand_window_start"] = start_date
    products["demand_window_end"] = end_date

    # Export results

    products.to_csv(
        REPORTS / "inventory_optimization.csv",
        index=False
    )

    products[[
        "product_id",
        "simulated_current_stock",
        "inventory_data_type"
    ]].to_csv(
        SIMULATED / "simulated_inventory.csv",
        index=False
    )

    # ABC classification summary

    abc_summary = (
        products.groupby("abc_class")
        .agg(
            total_products=("product_id", "count"),
            total_revenue=("revenue", "sum"),
            total_units=("total_units", "sum")
        )
        .reset_index()
    )

    abc_summary.to_csv(
        REPORTS / "abc_analysis.csv",
        index=False
    )

    # ABC Pareto chart

    plt.figure(figsize=(12, 6))

    plt.plot(
        np.arange(1, len(products) + 1),
        products["cumulative_revenue_pct"],
        color="#2563eb"
    )

    plt.axhline(
        80,
        color="#16a34a",
        linestyle="--",
        label="Class A threshold"
    )

    plt.axhline(
        95,
        color="#dc2626",
        linestyle="--",
        label="Class B threshold"
    )

    plt.title("ABC Inventory Classification")
    plt.xlabel("Products Ranked by Revenue")
    plt.ylabel("Cumulative Revenue (%)")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FIGURES / "10_abc_analysis.png",
        dpi=300
    )

    plt.close()

    # Inventory status chart

    status = products["inventory_status"].value_counts()

    plt.figure(figsize=(10, 6))

    status.plot(
        kind="bar",
        color="#0d9488"
    )

    plt.title("Simulated Inventory Status")
    plt.xlabel("Inventory Status")
    plt.ylabel("Number of Products")
    plt.xticks(rotation=15)
    plt.tight_layout()

    plt.savefig(
        FIGURES / "11_inventory_status.png",
        dpi=300
    )

    plt.close()

    print("\n--- ABC CLASSIFICATION ---")
    print(abc_summary.to_string(index=False))

    print("\n--- INVENTORY STATUS ---")
    print(status)

    print("\nTotal recommended replenishment units:")
    print(products["recommended_order_quantity"].sum())

    print("\nInventory optimization completed successfully!")
    print("Note: Current inventory levels are simulated.")


if __name__ == "__main__":
    run_inventory_optimization()