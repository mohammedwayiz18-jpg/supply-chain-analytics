"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE
Inventory Optimization Engine
"""

from pathlib import Path
from datetime import datetime, timezone

import json
import pandas as pd
import numpy as np

from sqlalchemy import text

from api.database import engine


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = (
    BASE_DIR / "reports" / "inventory"
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# LOAD LIVE INVENTORY
# ==========================================

def load_inventory():

    query = """
        SELECT
            product_id,
            product_name,
            category,
            stock_quantity,
            safety_stock,
            reorder_point,
            lead_time_days,
            inventory_status,
            stock_shortfall,
            recommended_reorder_quantity,
            updated_at
        FROM realtime.vw_inventory_monitor
        ORDER BY product_id
    """

    with engine.connect() as connection:

        inventory = pd.read_sql(
            text(query),
            connection
        )

    if inventory.empty:

        raise ValueError(
            "No inventory records available."
        )

    return inventory


# ==========================================
# VALIDATE INVENTORY
# ==========================================

def validate_inventory(df):

    numeric_columns = [
        "stock_quantity",
        "safety_stock",
        "reorder_point",
        "lead_time_days",
        "stock_shortfall",
        "recommended_reorder_quantity"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        )

        if (
            df[column].isna().any()
            or not np.isfinite(df[column]).all()
        ):

            raise ValueError(
                f"Invalid values in {column}"
            )

        if (df[column] < 0).any():

            raise ValueError(
                f"Negative values in {column}"
            )

    if df["product_id"].duplicated().any():

        raise ValueError(
            "Duplicate product IDs detected."
        )

    if df["product_id"].isna().any():

        raise ValueError(
            "Missing product IDs detected."
        )

    return df


# ==========================================
# INVENTORY RISK CLASSIFICATION
# ==========================================

def classify_risk(row):

    stock = row["stock_quantity"]

    safety = row["safety_stock"]

    reorder = row["reorder_point"]

    if stock == 0:

        return "Out of Stock"

    elif stock <= safety:

        return "Critical"

    elif stock <= reorder:

        return "Reorder Required"

    elif stock <= reorder * 1.20:

        return "Near Reorder"

    else:

        return "Healthy"


# ==========================================
# PURCHASE PRIORITY
# ==========================================

def purchase_priority(status):

    priorities = {

        "Out of Stock": "P1 - Immediate",

        "Critical": "P2 - Urgent",

        "Reorder Required": "P3 - High",

        "Near Reorder": "P4 - Monitor",

        "Healthy": "P5 - Normal"
    }

    return priorities.get(
        status,
        "Review Required"
    )


# ==========================================
# BUSINESS RECOMMENDATIONS
# ==========================================

def recommendation(row):

    status = row["risk_level"]

    quantity = int(
        row["recommended_reorder_quantity"]
    )

    if status == "Out of Stock":

        return (
            f"Review emergency procurement "
            f"of {quantity} units"
        )

    elif status == "Critical":

        return (
            f"Review urgent replenishment "
            f"of {quantity} units"
        )

    elif status == "Reorder Required":

        return (
            f"Review purchase request "
            f"for {quantity} units"
        )

    elif status == "Near Reorder":

        return "Monitor demand and supplier availability"

    else:

        return "No immediate action required"


# ==========================================
# INVENTORY OPTIMIZATION
# ==========================================

def optimize_inventory(df):

    df = df.copy()

    # Stock remaining above safety stock

    df["stock_above_safety"] = (
        df["stock_quantity"]
        - df["safety_stock"]
    )

    # Stock remaining above reorder point

    df["stock_above_reorder"] = (
        df["stock_quantity"]
        - df["reorder_point"]
    )

    # Reorder point coverage percentage

    df["reorder_coverage_pct"] = (

        df["stock_quantity"]

        / df["reorder_point"].replace(
            0,
            np.nan
        )

        * 100

    ).round(2)

    # Risk classification

    df["risk_level"] = df.apply(
        classify_risk,
        axis=1
    )

    # Purchase priority

    df["purchase_priority"] = (
        df["risk_level"].apply(
            purchase_priority
        )
    )

    # Existing database recommendation

    df["suggested_order_quantity"] = (
        df["recommended_reorder_quantity"]
    )

    # Projected stock after replenishment

    df["stock_after_replenishment"] = (
        df["stock_quantity"]
        + df["suggested_order_quantity"]
    )

    # Replenishment required flag

    df["reorder_required"] = (
        df["suggested_order_quantity"] > 0
    )

    # Business recommendations

    df["recommended_action"] = df.apply(
        recommendation,
        axis=1
    )

    df["analysis_timestamp"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return df.sort_values(
        ["purchase_priority", "stock_quantity"]
    )


# ==========================================
# GENERATE INVENTORY KPIs
# ==========================================

def generate_kpis(df):

    total_products = len(df)

    healthy = int(
        (df["risk_level"] == "Healthy").sum()
    )

    critical = int(
        (df["risk_level"] == "Critical").sum()
    )

    out_of_stock = int(
        (df["risk_level"] == "Out of Stock").sum()
    )

    near_reorder = int(
        (df["risk_level"] == "Near Reorder").sum()
    )

    reorder_required = int(
        df["reorder_required"].sum()
    )

    summary = {

        "total_products": total_products,

        "total_available_units": int(
            df["stock_quantity"].sum()
        ),

        "total_safety_stock": int(
            df["safety_stock"].sum()
        ),

        "total_reorder_points": int(
            df["reorder_point"].sum()
        ),

        "healthy_products": healthy,

        "critical_products": critical,

        "out_of_stock_products": out_of_stock,

        "near_reorder_products": near_reorder,

        "products_requiring_reorder": (
            reorder_required
        ),

        "total_recommended_purchase_units": int(
            df["suggested_order_quantity"].sum()
        ),

        "total_stock_shortfall": int(
            df["stock_shortfall"].sum()
        ),

        "projected_stock_after_purchase": int(
            df["stock_after_replenishment"].sum()
        ),

        "product_availability_pct": round(
            (df["stock_quantity"] > 0).sum()
            / total_products * 100,
            2
        ),

        "stockout_rate_pct": round(
            out_of_stock
            / total_products * 100,
            2
        ),

        "average_supplier_lead_time": round(
            float(df["lead_time_days"].mean()),
            2
        ),

        "generated_at": (
            datetime.now(timezone.utc).isoformat()
        )
    }

    return summary


# ==========================================
# CATEGORY ANALYSIS
# ==========================================

def category_analysis(df):

    category = (
        df.groupby(
            "category",
            as_index=False,
            dropna=False
        )
        .agg(

            total_products=(
                "product_id",
                "nunique"
            ),

            available_stock=(
                "stock_quantity",
                "sum"
            ),

            safety_stock=(
                "safety_stock",
                "sum"
            ),

            stock_shortfall=(
                "stock_shortfall",
                "sum"
            ),

            recommended_purchase=(
                "suggested_order_quantity",
                "sum"
            ),

            average_lead_time=(
                "lead_time_days",
                "mean"
            )
        )
    )

    return category


# ==========================================
# MAIN PIPELINE
# ==========================================

def run_inventory_optimizer():

    print("=" * 55)
    print("REAL-TIME INVENTORY OPTIMIZATION")
    print("=" * 55)

    print("\nConnecting to Neon PostgreSQL...")

    inventory = load_inventory()

    print("Database connected successfully!")

    print(
        "Products loaded:",
        len(inventory)
    )

    print("\nValidating inventory data...")

    inventory = validate_inventory(
        inventory
    )

    print("Validation successful!")

    print("\nAnalyzing inventory risks...")

    optimized = optimize_inventory(
        inventory
    )

    summary = generate_kpis(
        optimized
    )

    category = category_analysis(
        optimized
    )

    # Purchase recommendations

    purchase = optimized[
        optimized["reorder_required"]
    ].copy()

    # Inventory alerts

    alerts = optimized[
        optimized["risk_level"] != "Healthy"
    ].copy()

    # ======================================
    # SAVE REPORTS
    # ======================================

    optimized.to_csv(
        REPORT_DIR / "inventory_optimization.csv",
        index=False
    )

    purchase.to_csv(
        REPORT_DIR / "purchase_recommendations.csv",
        index=False
    )

    alerts.to_csv(
        REPORT_DIR / "inventory_alerts.csv",
        index=False
    )

    category.to_csv(
        REPORT_DIR / "category_analysis.csv",
        index=False
    )

    with open(
        REPORT_DIR / "inventory_summary.json",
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

    print("\n" + "=" * 55)
    print("INVENTORY ANALYSIS SUMMARY")
    print("=" * 55)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )

    print("\nPURCHASE RECOMMENDATIONS")

    print(
        purchase[
            [
                "product_name",
                "stock_quantity",
                "suggested_order_quantity",
                "purchase_priority"
            ]
        ].to_string(index=False)
    )

    print("\nINVENTORY ALERTS")

    print(
        alerts[
            [
                "product_name",
                "risk_level",
                "recommended_action"
            ]
        ].to_string(index=False)
    )

    print("\nInventory optimization completed!")

    print("Reports saved to:", REPORT_DIR)


if __name__ == "__main__":

    run_inventory_optimizer()