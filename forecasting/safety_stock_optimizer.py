"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Dynamic Safety Stock Optimization
"""

import json
import math
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timezone
from statistics import NormalDist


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
    / "optimization"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

SERVICE_LEVEL = 0.95

Z_SCORE = NormalDist().inv_cdf(SERVICE_LEVEL)

MIN_ACTIVE_DAYS = 7


# ==========================================
# LOAD DEMAND DATA
# ==========================================

def load_data():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            "Run forecasting.live_demand first."
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:

        raise ValueError(
            "Demand report is empty."
        )

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days",
        "average_daily_demand",
        "demand_std_dev",
        "observed_active_days"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    numeric_columns = required_columns[3:]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

    for column in [
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days",
        "observed_active_days"
    ]:

        if (
            df[column].isna().any()
            or not np.isfinite(df[column]).all()
            or (df[column] < 0).any()
        ):

            raise ValueError(
                f"Invalid values in {column}"
            )

    if df["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate product IDs detected."
        )

    return df


# ==========================================
# DEMAND HISTORY VALIDATION
# ==========================================

def check_eligibility(row):

    if row["observed_active_days"] < MIN_ACTIVE_DAYS:

        return "Insufficient History"

    if (
        not np.isfinite(row["average_daily_demand"])
        or row["average_daily_demand"] <= 0
    ):

        return "Insufficient Demand"

    if (
        not np.isfinite(row["demand_std_dev"])
        or row["demand_std_dev"] < 0
    ):

        return "Invalid Demand Variability"

    if row["lead_time_days"] <= 0:

        return "Invalid Lead Time"

    return "Eligible"


# ==========================================
# DYNAMIC SAFETY STOCK
# ==========================================

def calculate_safety_stock(row):

    if row["optimization_status"] != "Eligible":

        return int(row["safety_stock"])

    standard_deviation = row["demand_std_dev"]

    lead_time = row["lead_time_days"]

    safety_stock = (
        Z_SCORE
        * standard_deviation
        * math.sqrt(lead_time)
    )

    return math.ceil(safety_stock)


# ==========================================
# DYNAMIC REORDER POINT
# ==========================================

def calculate_reorder_point(row):

    if row["optimization_status"] != "Eligible":

        return int(row["reorder_point"])

    demand = row["average_daily_demand"]

    lead_time = row["lead_time_days"]

    safety_stock = row["dynamic_safety_stock"]

    reorder_point = (
        demand * lead_time
    ) + safety_stock

    return math.ceil(reorder_point)


# ==========================================
# INVENTORY RISK CLASSIFICATION
# ==========================================

def classify_inventory(row):

    stock = row["stock_quantity"]

    safety = row["dynamic_safety_stock"]

    reorder = row["dynamic_reorder_point"]

    if stock == 0:

        return "Out of Stock"

    if stock <= safety:

        return "Critical"

    if stock <= reorder:

        return "Reorder Required"

    if stock <= reorder * 1.20:

        return "Near Reorder"

    return "Healthy"


# ==========================================
# BUSINESS RECOMMENDATIONS
# ==========================================

def generate_recommendation(row):

    status = row["optimized_inventory_status"]

    if status == "Out of Stock":

        return "Review emergency replenishment"

    if status == "Critical":

        return "Review urgent procurement"

    if status == "Reorder Required":

        return "Review replenishment requirement"

    if status == "Near Reorder":

        return "Monitor inventory closely"

    if row["optimization_status"] != "Eligible":

        return "Retain existing inventory settings"

    if row["safety_stock_difference"] > 0:

        return "Review higher safety stock"

    if row["safety_stock_difference"] < 0:

        return "Review potential excess safety stock"

    return "Maintain current inventory"


# ==========================================
# OPTIMIZATION ENGINE
# ==========================================

def optimize_inventory(df):

    df = df.copy()

    df["service_level_pct"] = (
        SERVICE_LEVEL * 100
    )

    df["z_score"] = round(
        Z_SCORE,
        4
    )

    df["optimization_status"] = df.apply(
        check_eligibility,
        axis=1
    )

    df["dynamic_safety_stock"] = df.apply(
        calculate_safety_stock,
        axis=1
    )

    df["dynamic_reorder_point"] = df.apply(
        calculate_reorder_point,
        axis=1
    )

    df["safety_stock_difference"] = (
        df["dynamic_safety_stock"]
        - df["safety_stock"]
    )

    df["reorder_point_difference"] = (
        df["dynamic_reorder_point"]
        - df["reorder_point"]
    )

    df["stock_shortfall"] = (
        df["dynamic_reorder_point"]
        - df["stock_quantity"]
    ).clip(lower=0)

    df["optimized_inventory_status"] = df.apply(
        classify_inventory,
        axis=1
    )

    df["recommended_action"] = df.apply(
        generate_recommendation,
        axis=1
    )

    df["calculation_method"] = np.where(
        df["optimization_status"] == "Eligible",
        "Demand-Based Scenario",
        "Existing Inventory Policy"
    )

    df["analysis_timestamp"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return df


# ==========================================
# GENERATE EXECUTIVE KPIs
# ==========================================

def generate_summary(df):

    eligible = df[
        df["optimization_status"] == "Eligible"
    ]

    summary = {

        "total_products": int(len(df)),

        "service_level_pct": SERVICE_LEVEL * 100,

        "z_score": round(Z_SCORE, 4),

        "minimum_active_days": MIN_ACTIVE_DAYS,

        "eligible_products": int(len(eligible)),

        "existing_policy_products": int(
            len(df) - len(eligible)
        ),

        "optimization_coverage_pct": round(
            len(eligible) / len(df) * 100,
            2
        ),

        "existing_safety_stock": int(
            df["safety_stock"].sum()
        ),

        "proposed_safety_stock": int(
            df["dynamic_safety_stock"].sum()
        ),

        "safety_stock_difference": int(
            df["safety_stock_difference"].sum()
        ),

        "existing_reorder_points": int(
            df["reorder_point"].sum()
        ),

        "proposed_reorder_points": int(
            df["dynamic_reorder_point"].sum()
        ),

        "total_stock_shortfall": int(
            df["stock_shortfall"].sum()
        ),

        "out_of_stock_products": int(
            (
                df["optimized_inventory_status"]
                == "Out of Stock"
            ).sum()
        ),

        "critical_products": int(
            (
                df["optimized_inventory_status"]
                == "Critical"
            ).sum()
        ),

        "healthy_products": int(
            (
                df["optimized_inventory_status"]
                == "Healthy"
            ).sum()
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# SERVICE LEVEL SCENARIO ANALYSIS
# ==========================================

def service_level_analysis(df):

    scenarios = []

    service_levels = [
        0.90,
        0.95,
        0.975,
        0.99
    ]

    for level in service_levels:

        z = NormalDist().inv_cdf(level)

        for _, row in df.iterrows():

            eligible = (
                row["optimization_status"]
                == "Eligible"
            )

            if eligible:

                safety = math.ceil(
                    z
                    * row["demand_std_dev"]
                    * math.sqrt(
                        row["lead_time_days"]
                    )
                )

                reorder = math.ceil(
                    row["average_daily_demand"]
                    * row["lead_time_days"]
                    + safety
                )

            else:

                safety = int(
                    row["safety_stock"]
                )

                reorder = int(
                    row["reorder_point"]
                )

            scenarios.append({

                "product_id": row["product_id"],

                "product_name": row["product_name"],

                "service_level_pct": level * 100,

                "z_score": round(z, 4),

                "safety_stock": safety,

                "reorder_point": reorder,

                "scenario_eligible": eligible,

                "optimization_status": (
                    row["optimization_status"]
                )
            })

    return pd.DataFrame(scenarios)


# ==========================================
# MAIN PIPELINE
# ==========================================

def run_optimizer():

    print("=" * 55)
    print("DYNAMIC SAFETY STOCK OPTIMIZATION")
    print("=" * 55)

    print("\nLoading demand analytics...")

    df = load_data()

    print("Products loaded:", len(df))

    print(
        "Target service level:",
        SERVICE_LEVEL * 100,
        "%"
    )

    print("Z-score:", round(Z_SCORE, 4))

    print("\nCalculating safety stock...")

    optimized = optimize_inventory(df)

    print("Calculating reorder points...")

    summary = generate_summary(optimized)

    print("Generating service level scenarios...")

    scenarios = service_level_analysis(
        optimized
    )

    # Save optimization report

    optimized.to_csv(
        OUTPUT_DIR / "safety_stock_optimization.csv",
        index=False
    )

    # Save scenario report

    scenarios.to_csv(
        OUTPUT_DIR / "service_level_analysis.csv",
        index=False
    )

    # Save business recommendations

    recommendations = optimized[
        [
            "product_id",
            "product_name",
            "stock_quantity",
            "safety_stock",
            "dynamic_safety_stock",
            "reorder_point",
            "dynamic_reorder_point",
            "optimized_inventory_status",
            "calculation_method",
            "recommended_action"
        ]
    ]

    recommendations.to_csv(
        OUTPUT_DIR / "optimization_recommendations.csv",
        index=False
    )

    # Save executive summary

    with open(
        OUTPUT_DIR / "optimization_summary.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    print("\n" + "=" * 55)
    print("OPTIMIZATION SUMMARY")
    print("=" * 55)

    print(json.dumps(summary, indent=4))

    print("\nPRODUCT-LEVEL RECOMMENDATIONS")

    print(
        recommendations[
            [
                "product_name",
                "dynamic_safety_stock",
                "dynamic_reorder_point",
                "optimized_inventory_status"
            ]
        ].to_string(index=False)
    )

    if summary["eligible_products"] == 0:

        print(
            "\nNOTICE: Insufficient demand history."
        )

        print(
            "Existing inventory settings retained."
        )

    print("\nOptimization completed successfully!")

    print("Reports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_optimizer()