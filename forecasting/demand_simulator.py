"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
90-Day Synthetic Demand Simulator
"""

import json
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "reports"
    / "demand"
    / "live_product_demand.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "reports"
    / "simulation"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

SIMULATION_DAYS = 90

RANDOM_SEED = 42

TEST_DAYS = 30


# ==========================================
# SYNTHETIC DEMAND ASSUMPTIONS
# ==========================================

BASE_DEMAND = {

    "P001": 12,
    "P002": 8,
    "P003": 18,
    "P004": 5,
    "P005": 9,
    "P006": 14,
    "P007": 16,
    "P008": 6
}


# ==========================================
# LOAD PRODUCT CATALOG
# ==========================================

def load_products():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            "Run forecasting.live_demand first."
        )

    df = pd.read_csv(INPUT_FILE)

    required = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    products = df[required].copy()

    if products.empty:

        raise ValueError(
            "No products available."
        )

    if products["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate product IDs detected."
        )

    return products.sort_values("product_id")


# ==========================================
# GENERATE SYNTHETIC DAILY DEMAND
# ==========================================

def simulate_demand(products):

    rng = np.random.default_rng(RANDOM_SEED)

    end_date = (
        pd.Timestamp.now(tz="UTC").normalize()
        - pd.Timedelta(days=1)
    )

    dates = pd.date_range(
        end=end_date,
        periods=SIMULATION_DAYS,
        freq="D"
    )

    records = []

    for _, product in products.iterrows():

        product_id = product["product_id"]

        product_name = product["product_name"]

        base = BASE_DEMAND.get(
            product_id,
            10
        )

        print("Simulating:", product_name)

        for index, date in enumerate(dates):

            # Weekend demand increase

            is_weekend = date.dayofweek >= 5

            weekend_factor = (
                1.30 if is_weekend else 1.0
            )

            # Gradual demand growth

            trend_factor = (
                1 + 0.10 * index
                / (SIMULATION_DAYS - 1)
            )

            # Promotional event probability

            promotion = bool(
                rng.random() < 0.08
            )

            promotion_factor = (
                rng.uniform(1.4, 2.2)
                if promotion else 1.0
            )

            # Daily demand fluctuation

            variation = rng.uniform(
                0.75,
                1.25
            )

            expected_demand = (
                base
                * weekend_factor
                * trend_factor
                * promotion_factor
                * variation
            )

            # Non-negative integer demand

            quantity = int(
                rng.poisson(expected_demand)
            )

            records.append({

                "order_date": date.date(),

                "product_id": product_id,

                "product_name": product_name,

                "category": product["category"],

                "daily_demand": quantity,

                "day_name": date.day_name(),

                "is_weekend": is_weekend,

                "promotion": promotion,

                "base_demand": base,

                "data_source": "Synthetic Simulation"
            })

    return pd.DataFrame(records)


# ==========================================
# PRODUCT DEMAND STATISTICS
# ==========================================

def calculate_statistics(demand, products):

    stats = (
        demand.groupby(
            "product_id",
            as_index=False
        )
        .agg(

            total_units_ordered=(
                "daily_demand",
                "sum"
            ),

            average_daily_demand=(
                "daily_demand",
                "mean"
            ),

            demand_std_dev=(
                "daily_demand",
                "std"
            ),

            minimum_daily_demand=(
                "daily_demand",
                "min"
            ),

            maximum_daily_demand=(
                "daily_demand",
                "max"
            ),

            observed_active_days=(
                "order_date",
                "nunique"
            ),

            promotion_days=(
                "promotion",
                "sum"
            )
        )
    )

    result = products.merge(
        stats,
        on="product_id",
        how="left",
        validate="one_to_one"
    )

    result["demand_variability_pct"] = (

        result["demand_std_dev"]

        / result["average_daily_demand"].replace(
            0,
            np.nan
        )

        * 100
    ).round(2)

    result["demand_rank"] = (

        result["total_units_ordered"]

        .rank(
            ascending=False,
            method="dense"
        )

        .astype(int)
    )

    result["data_source"] = (
        "Synthetic Simulation"
    )

    return result.sort_values("demand_rank")


# ==========================================
# FORECAST TRAINING AND TESTING DATA
# ==========================================

def split_data(demand):

    unique_dates = sorted(
        demand["order_date"].unique()
    )

    cutoff = unique_dates[-TEST_DAYS]

    train = demand[
        demand["order_date"] < cutoff
    ].copy()

    test = demand[
        demand["order_date"] >= cutoff
    ].copy()

    return train, test


# ==========================================
# CATEGORY ANALYSIS
# ==========================================

def category_analysis(demand):

    category = (
        demand.groupby(
            "category",
            as_index=False
        )
        .agg(

            total_units=(
                "daily_demand",
                "sum"
            ),

            total_products=(
                "product_id",
                "nunique"
            ),

            promotion_events=(
                "promotion",
                "sum"
            )
        )
    )

    category["average_daily_category_demand"] = (
        category["total_units"]
        / SIMULATION_DAYS
    ).round(2)

    return category.sort_values(
        "total_units",
        ascending=False
    )


# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

def generate_summary(
    demand,
    products,
    stats,
    train,
    test
):

    top_product = stats.iloc[0]

    summary = {

        "data_source": "Synthetic Simulation",

        "simulation_days": SIMULATION_DAYS,

        "random_seed": RANDOM_SEED,

        "total_products": int(len(products)),

        "total_records": int(len(demand)),

        "total_simulated_units": int(
            demand["daily_demand"].sum()
        ),

        "average_daily_units": round(
            float(
                demand["daily_demand"].sum()
                / SIMULATION_DAYS
            ),
            2
        ),

        "training_days": int(
            train["order_date"].nunique()
        ),

        "testing_days": int(
            test["order_date"].nunique()
        ),

        "training_records": int(len(train)),

        "testing_records": int(len(test)),

        "promotion_events": int(
            demand["promotion"].sum()
        ),

        "highest_demand_product": str(
            top_product["product_name"]
        ),

        "highest_demand_units": int(
            top_product["total_units_ordered"]
        ),

        "start_date": str(
            demand["order_date"].min()
        ),

        "end_date": str(
            demand["order_date"].max()
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# MAIN SIMULATION PIPELINE
# ==========================================

def run_simulation():

    print("=" * 60)

    print("90-DAY HISTORICAL DEMAND SIMULATION")

    print("=" * 60)

    print("\nLoading product catalog...")

    products = load_products()

    print("Products loaded:", len(products))

    print("\nGenerating synthetic demand...")

    demand = simulate_demand(products)

    expected_records = (
        len(products) * SIMULATION_DAYS
    )

    if len(demand) != expected_records:

        raise ValueError(
            "Unexpected simulation record count."
        )

    if demand.duplicated(
        ["product_id", "order_date"]
    ).any():

        raise ValueError(
            "Duplicate product-date records."
        )

    print("\nCalculating demand statistics...")

    stats = calculate_statistics(
        demand,
        products
    )

    print("Preparing training and testing data...")

    train, test = split_data(demand)

    print("Generating category analysis...")

    category = category_analysis(demand)

    summary = generate_summary(
        demand,
        products,
        stats,
        train,
        test
    )

    # ======================================
    # SAVE GENERATED REPORTS
    # ======================================

    demand.to_csv(
        OUTPUT_DIR / "simulated_daily_demand.csv",
        index=False
    )

    stats.to_csv(
        OUTPUT_DIR / "simulated_product_demand.csv",
        index=False,
        float_format="%.4f"
    )

    train.to_csv(
        OUTPUT_DIR / "training_demand.csv",
        index=False
    )

    test.to_csv(
        OUTPUT_DIR / "testing_demand.csv",
        index=False
    )

    category.to_csv(
        OUTPUT_DIR / "simulated_category_demand.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "simulation_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    # ======================================
    # DISPLAY RESULTS
    # ======================================

    print("\n" + "=" * 60)

    print("SIMULATION SUMMARY")

    print("=" * 60)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nPRODUCT DEMAND STATISTICS")

    print(
        stats[
            [
                "product_name",
                "total_units_ordered",
                "average_daily_demand",
                "demand_std_dev",
                "demand_rank"
            ]
        ].round(2).to_string(index=False)
    )

    print("\nSimulation completed successfully!")

    print("Reports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_simulation()