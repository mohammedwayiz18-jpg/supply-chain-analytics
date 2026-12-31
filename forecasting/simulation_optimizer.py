"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE
Simulation-Based Inventory Optimization
"""

import json
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timezone

from forecasting.safety_stock_optimizer import (
    optimize_inventory,
    generate_summary as optimization_summary,
    service_level_analysis
)

from forecasting.stockout_prediction import (
    generate_predictions,
    generate_summary as stockout_summary
)


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = (
    BASE_DIR / "reports" / "simulation"
)

OUTPUT_DIR = (
    BASE_DIR / "reports" / "simulation_optimization"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# LOAD SIMULATION DATA
# ==========================================

def load_simulation_data():

    input_file = (
        INPUT_DIR / "simulated_product_demand.csv"
    )

    if not input_file.exists():

        raise FileNotFoundError(
            "Run forecasting.demand_simulator first."
        )

    df = pd.read_csv(input_file)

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
        "observed_active_days",
        "data_source"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df.empty:

        raise ValueError(
            "Simulation dataset is empty."
        )

    if df["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate product IDs detected."
        )

    if not (
        df["data_source"] == "Synthetic Simulation"
    ).all():

        raise ValueError(
            "Unexpected data source."
        )

    numeric_columns = [
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days",
        "average_daily_demand",
        "demand_std_dev",
        "observed_active_days"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

        if (
            df[column].isna().any()
            or not np.isfinite(df[column]).all()
            or (df[column] < 0).any()
        ):

            raise ValueError(
                f"Invalid values in {column}"
            )

    return df


# ==========================================
# VERIFY SIMULATION HISTORY
# ==========================================

def verify_simulation(df):

    daily = pd.read_csv(
        INPUT_DIR / "simulated_daily_demand.csv",
        parse_dates=["order_date"]
    )

    if daily.duplicated(
        ["product_id", "order_date"]
    ).any():

        raise ValueError(
            "Duplicate product-date records."
        )

    if set(daily["product_id"]) != set(
        df["product_id"]
    ):

        raise ValueError(
            "Product catalog mismatch."
        )

    history = daily.groupby(
        "product_id"
    )["order_date"].nunique()

    if not (history == 90).all():

        raise ValueError(
            "Some products do not have 90 days of history."
        )

    if not (df["observed_active_days"] == 90).all():

        raise ValueError(
            "Incorrect demand history summary."
        )

    if daily["order_date"].nunique() != 90:

        raise ValueError(
            "Unexpected simulation date count."
        )

    print("Historical records:", len(daily))

    print("Products verified:", len(history))

    print("Simulation history: 90 days")

    return daily


# ==========================================
# INVENTORY POLICY COMPARISON
# ==========================================

def compare_inventory_policies(df):

    comparison = df[
        [
            "product_id",
            "product_name",
            "category",
            "stock_quantity",
            "average_daily_demand",
            "demand_std_dev",
            "lead_time_days",
            "safety_stock",
            "dynamic_safety_stock",
            "reorder_point",
            "dynamic_reorder_point",
            "optimization_status"
        ]
    ].copy()

    comparison["safety_stock_change"] = (
        comparison["dynamic_safety_stock"]
        - comparison["safety_stock"]
    )

    comparison["reorder_point_change"] = (
        comparison["dynamic_reorder_point"]
        - comparison["reorder_point"]
    )

    comparison["safety_stock_change_pct"] = (

        comparison["safety_stock_change"]

        / comparison["safety_stock"].replace(
            0,
            np.nan
        )

        * 100
    ).round(2)

    comparison["reorder_point_change_pct"] = (

        comparison["reorder_point_change"]

        / comparison["reorder_point"].replace(
            0,
            np.nan
        )

        * 100
    ).round(2)

    comparison["data_source"] = (
        "Synthetic Simulation"
    )

    return comparison


# ==========================================
# GENERATE PRIORITY ALERTS
# ==========================================

def generate_priority_alerts(predictions):

    alert_levels = [
        "Out of Stock",
        "Critical",
        "High Risk",
        "Medium Risk",
        "Near Reorder",
        "Reorder Required"
    ]

    alerts = predictions[
        predictions["stockout_risk"].isin(
            alert_levels
        )
    ].copy()

    return alerts.sort_values(
        ["alert_priority", "stock_quantity"]
    )


# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

def generate_executive_summary(
    optimized,
    predictions,
    alerts,
    daily
):

    optimization = optimization_summary(
        optimized
    )

    stockout = stockout_summary(
        predictions
    )

    eligible = predictions[
        predictions["prediction_status"]
        == "Eligible"
    ]

    summary = {

        "data_source": "Synthetic Simulation",

        "simulation_days": int(
            daily["order_date"].nunique()
        ),

        "total_simulated_records": int(
            len(daily)
        ),

        "total_products": int(
            len(optimized)
        ),

        "total_available_units": int(
            optimized["stock_quantity"].sum()
        ),

        "service_level_pct": (
            optimization["service_level_pct"]
        ),

        "optimization_coverage_pct": (
            optimization["optimization_coverage_pct"]
        ),

        "prediction_coverage_pct": (
            stockout["prediction_coverage_pct"]
        ),

        "existing_safety_stock": (
            optimization["existing_safety_stock"]
        ),

        "dynamic_safety_stock": (
            optimization["proposed_safety_stock"]
        ),

        "safety_stock_difference": (
            optimization["safety_stock_difference"]
        ),

        "existing_reorder_points": (
            optimization["existing_reorder_points"]
        ),

        "dynamic_reorder_points": (
            optimization["proposed_reorder_points"]
        ),

        "total_stock_shortfall": (
            optimization["total_stock_shortfall"]
        ),

        "out_of_stock_products": (
            stockout["out_of_stock_products"]
        ),

        "critical_products": (
            stockout["critical_products"]
        ),

        "high_risk_products": (
            stockout["high_risk_products"]
        ),

        "medium_risk_products": (
            stockout["medium_risk_products"]
        ),

        "total_priority_alerts": int(
            len(alerts)
        ),

        "stockout_date_predictions": int(
            predictions[
                "estimated_stockout_date"
            ].notna().sum()
        ),

        "average_inventory_days": (

            round(
                float(
                    eligible[
                        "inventory_days_remaining"
                    ].mean()
                ),
                2
            )

            if not eligible.empty
            else None
        ),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return summary


# ==========================================
# MAIN ANALYTICS PIPELINE
# ==========================================

def run_simulation_optimizer():

    print("=" * 65)

    print("SIMULATION-BASED INVENTORY OPTIMIZATION")

    print("=" * 65)

    print("\nLoading simulated demand data...")

    df = load_simulation_data()

    print("Products loaded:", len(df))

    print("\nValidating historical demand...")

    daily = verify_simulation(df)

    print("Validation successful!")

    # ======================================
    # SAFETY STOCK OPTIMIZATION
    # ======================================

    print("\nCalculating dynamic safety stock...")

    optimized = optimize_inventory(
        df.copy()
    )

    print("Calculating dynamic reorder points...")

    print("Running service level analysis...")

    scenarios = service_level_analysis(
        optimized
    )

    scenarios["data_source"] = (
        "Synthetic Simulation"
    )

    # ======================================
    # STOCKOUT PREDICTION
    # ======================================

    print("\nCalculating inventory coverage...")

    optimized["analysis_timestamp"] = (
        pd.to_datetime(
            optimized["analysis_timestamp"],
            utc=True
        )
    )

    print("Estimating stockout dates...")

    predictions = generate_predictions(
        optimized.copy()
    )

    print("Generating inventory alerts...")

    alerts = generate_priority_alerts(
        predictions
    )

    print("Comparing inventory policies...")

    comparison = compare_inventory_policies(
        optimized
    )

    summary = generate_executive_summary(
        optimized,
        predictions,
        alerts,
        daily
    )

    # ======================================
    # SAVE REPORTS
    # ======================================

    optimized.to_csv(
        OUTPUT_DIR / "optimized_inventory.csv",
        index=False
    )

    predictions.to_csv(
        OUTPUT_DIR / "stockout_predictions.csv",
        index=False
    )

    alerts.to_csv(
        OUTPUT_DIR / "priority_alerts.csv",
        index=False
    )

    comparison.to_csv(
        OUTPUT_DIR / "policy_comparison.csv",
        index=False
    )

    scenarios.to_csv(
        OUTPUT_DIR / "service_level_analysis.csv",
        index=False
    )

    with open(
        OUTPUT_DIR / "executive_summary.json",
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
    # DISPLAY EXECUTIVE RESULTS
    # ======================================

    print("\n" + "=" * 65)

    print("EXECUTIVE OPTIMIZATION SUMMARY")

    print("=" * 65)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nSAFETY STOCK COMPARISON")

    print(
        comparison[
            [
                "product_name",
                "safety_stock",
                "dynamic_safety_stock",
                "safety_stock_change"
            ]
        ].to_string(index=False)
    )

    print("\nREORDER POINT COMPARISON")

    print(
        comparison[
            [
                "product_name",
                "reorder_point",
                "dynamic_reorder_point",
                "reorder_point_change"
            ]
        ].to_string(index=False)
    )

    print("\nSTOCKOUT PREDICTIONS")

    print(
        predictions[
            [
                "product_name",
                "stock_quantity",
                "inventory_days_remaining",
                "estimated_stockout_date",
                "stockout_risk"
            ]
        ].to_string(index=False)
    )

    print("\nPRIORITY ALERTS")

    print(
        alerts[
            [
                "product_name",
                "alert_priority",
                "recommended_action"
            ]
        ].to_string(index=False)
    )

    print("\n" + "=" * 65)

    print("SIMULATION OPTIMIZATION COMPLETED")

    print("=" * 65)

    print("\nReports saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    run_simulation_optimizer()