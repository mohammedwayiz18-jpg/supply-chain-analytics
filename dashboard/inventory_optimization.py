"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Inventory Optimization Dashboard
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = (
    BASE_DIR / "reports"
    / "simulation_optimization"
)

RISK_COLORS = {
    "Out of Stock": "#DC2626",
    "Critical": "#F97316",
    "High Risk": "#EF4444",
    "Medium Risk": "#EAB308",
    "Near Reorder": "#F59E0B",
    "Reorder Required": "#A855F7",
    "Low Risk": "#22C55E",
    "Insufficient History": "#64748B"
}


# ==========================================
# CHART FORMATTING
# ==========================================

def show_chart(fig, key, height=420):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=height,
        title_font_size=17,
        legend_title_text="",
        margin=dict(
            l=30,
            r=30,
            t=65,
            b=40
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key
    )


# ==========================================
# LOAD REPORTS
# ==========================================

def load_reports():

    inventory = pd.read_csv(
        REPORT_DIR / "stockout_predictions.csv"
    )

    comparison = pd.read_csv(
        REPORT_DIR / "policy_comparison.csv"
    )

    scenarios = pd.read_csv(
        REPORT_DIR / "service_level_analysis.csv"
    )

    inventory["estimated_stockout_date"] = (
        pd.to_datetime(
            inventory["estimated_stockout_date"],
            errors="coerce"
        )
    )

    return inventory, comparison, scenarios


# ==========================================
# EXECUTIVE KPI CARDS
# ==========================================

def render_kpis(df):

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Products",
        df["product_id"].nunique()
    )

    c2.metric(
        "Available Inventory",
        f"{df['stock_quantity'].sum():,.0f}"
    )

    c3.metric(
        "Dynamic Safety Stock",
        f"{df['dynamic_safety_stock'].sum():,.0f}"
    )

    c4.metric(
        "Dynamic Reorder Points",
        f"{df['dynamic_reorder_point'].sum():,.0f}"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Out of Stock",
        int(
            (df["stock_quantity"] == 0).sum()
        )
    )

    c6.metric(
        "Critical Products",
        int(
            (df["stockout_risk"] == "Critical").sum()
        )
    )

    c7.metric(
        "Stock Shortfall",
        f"{df['stock_shortfall'].sum():,.0f}"
    )

    eligible = df[
        df["prediction_status"] == "Eligible"
    ]

    average_days = eligible[
        "inventory_days_remaining"
    ].mean()

    c8.metric(
        "Average Coverage",
        f"{average_days:.2f} days"
        if pd.notna(average_days)
        else "N/A"
    )


# ==========================================
# INVENTORY RISK DISTRIBUTION
# ==========================================

def render_risk_analysis(df):

    st.subheader("Inventory Risk Intelligence")

    left, right = st.columns(2)

    with left:

        risk = (
            df.groupby("stockout_risk")
            .size()
            .reset_index(name="products")
        )

        fig = px.pie(
            risk,
            names="stockout_risk",
            values="products",
            color="stockout_risk",
            color_discrete_map=RISK_COLORS,
            hole=0.60,
            title="Inventory Risk Distribution"
        )

        fig.update_traces(
            textinfo="percent+label"
        )

        show_chart(
            fig,
            "optimization_risk_donut"
        )

    with right:

        stock = df.sort_values(
            "stock_quantity"
        )

        fig = px.bar(
            stock,
            x="stock_quantity",
            y="product_name",
            orientation="h",
            color="stockout_risk",
            color_discrete_map=RISK_COLORS,
            title="Available Inventory by Product",
            labels={
                "stock_quantity": "Available Units",
                "product_name": "Product"
            }
        )

        show_chart(
            fig,
            "optimization_available_stock"
        )


# ==========================================
# SAFETY STOCK COMPARISON
# ==========================================

def render_policy_comparison(df):

    st.subheader("Inventory Policy Optimization")

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=df["product_name"],
                y=df["safety_stock"],
                name="Existing",
                marker_color="#64748B"
            )
        )

        fig.add_trace(
            go.Bar(
                x=df["product_name"],
                y=df["dynamic_safety_stock"],
                name="Dynamic",
                marker_color="#22C55E"
            )
        )

        fig.update_layout(
            title="Existing vs Dynamic Safety Stock",
            barmode="group",
            yaxis_title="Units"
        )

        show_chart(
            fig,
            "optimization_safety_stock"
        )

    with right:

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=df["product_name"],
                y=df["reorder_point"],
                name="Existing",
                marker_color="#64748B"
            )
        )

        fig.add_trace(
            go.Bar(
                x=df["product_name"],
                y=df["dynamic_reorder_point"],
                name="Dynamic",
                marker_color="#38BDF8"
            )
        )

        fig.update_layout(
            title="Existing vs Dynamic Reorder Points",
            barmode="group",
            yaxis_title="Units"
        )

        show_chart(
            fig,
            "optimization_reorder_points"
        )


# ==========================================
# INVENTORY COVERAGE
# ==========================================

def render_inventory_coverage(df):

    st.subheader("Inventory Coverage and Supplier Lead Time")

    coverage = df.dropna(
        subset=["inventory_days_remaining"]
    ).copy()

    if coverage.empty:

        st.info(
            "Inventory coverage estimates unavailable."
        )

        return

    coverage = coverage.sort_values(
        "inventory_days_remaining"
    )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=coverage["product_name"],
            y=coverage["inventory_days_remaining"],
            name="Inventory Days Remaining",
            marker_color="#38BDF8"
        )
    )

    fig.add_trace(
        go.Bar(
            x=coverage["product_name"],
            y=coverage["lead_time_days"],
            name="Supplier Lead Time",
            marker_color="#F59E0B"
        )
    )

    fig.update_layout(
        title="Inventory Coverage vs Supplier Lead Time",
        barmode="group",
        yaxis_title="Days"
    )

    show_chart(
        fig,
        "optimization_coverage"
    )

    shortage = coverage[
        coverage["inventory_days_remaining"]
        < coverage["lead_time_days"]
    ]

    if not shortage.empty:

        st.warning(
            f"{len(shortage)} products have inventory "
            "coverage below supplier lead time."
        )


# ==========================================
# STOCKOUT PREDICTION TIMELINE
# ==========================================

def render_stockout_timeline(df):

    st.subheader("Predicted Stockout Timeline")

    timeline = df.dropna(
        subset=["estimated_stockout_date"]
    ).copy()

    if timeline.empty:

        st.info(
            "No future stockout dates available."
        )

        return

    timeline = timeline.sort_values(
        "estimated_stockout_date"
    )

    fig = px.scatter(
        timeline,
        x="estimated_stockout_date",
        y="product_name",
        color="stockout_risk",
        color_discrete_map=RISK_COLORS,
        hover_data=[
            "stock_quantity",
            "average_daily_demand",
            "inventory_days_remaining",
            "lead_time_days"
        ],
        title="Estimated Product Stockout Dates",
        labels={
            "estimated_stockout_date": "Estimated Date",
            "product_name": "Product"
        }
    )

    fig.update_traces(
        marker=dict(
            size=18,
            line=dict(
                width=1,
                color="white"
            )
        )
    )

    show_chart(
        fig,
        "optimization_stockout_timeline",
        450
    )

    st.caption(
        "Estimated dates assume constant simulated "
        "daily demand and no incoming replenishment."
    )


# ==========================================
# SERVICE LEVEL SIMULATION
# ==========================================

def render_service_levels(scenarios):

    st.subheader("Interactive Service Level Simulation")

    available_levels = sorted(
        scenarios["service_level_pct"]
        .unique()
        .tolist()
    )

    if not available_levels:

        st.info("No service level scenarios available.")

        return

    selected_level = st.select_slider(
        "Select Target Service Level",
        options=available_levels,
        value=(
            95.0
            if 95.0 in available_levels
            else available_levels[0]
        ),
        format_func=lambda value: f"{value:g}%",
        key="optimization_service_level"
    )

    selected = scenarios[
        scenarios["service_level_pct"]
        == selected_level
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Selected Service Level",
        f"{selected_level:g}%"
    )

    c2.metric(
        "Required Safety Stock",
        f"{selected['safety_stock'].sum():,.0f}"
    )

    c3.metric(
        "Total Reorder Points",
        f"{selected['reorder_point'].sum():,.0f}"
    )

    summary = (
        scenarios.groupby(
            "service_level_pct",
            as_index=False
        )
        .agg(
            safety_stock=("safety_stock", "sum"),
            reorder_point=("reorder_point", "sum")
        )
    )

    left, right = st.columns(2)

    with left:

        fig = px.line(
            summary,
            x="service_level_pct",
            y="safety_stock",
            markers=True,
            title="Service Level vs Safety Stock",
            labels={
                "service_level_pct": "Service Level (%)",
                "safety_stock": "Required Units"
            }
        )

        fig.update_traces(
            line_color="#22C55E",
            line_width=3,
            marker_size=10
        )

        show_chart(
            fig,
            "optimization_service_curve"
        )

    with right:

        fig = px.bar(
            selected,
            x="product_name",
            y="safety_stock",
            color="safety_stock",
            color_continuous_scale="Blues",
            title=f"Safety Stock at {selected_level:g}%",
            labels={
                "product_name": "Product",
                "safety_stock": "Units"
            }
        )

        show_chart(
            fig,
            "optimization_service_product"
        )

    st.caption(
        "The slider changes this scenario section only. "
        "The main dashboard uses the original 95% policy."
    )


# ==========================================
# PRIORITY ALERT CENTER
# ==========================================

def render_alerts(df):

    st.subheader("Inventory Priority Alert Center")

    priorities = [
        "Out of Stock",
        "Critical",
        "High Risk",
        "Medium Risk",
        "Reorder Required",
        "Near Reorder"
    ]

    alerts = df[
        df["stockout_risk"].isin(priorities)
    ].sort_values("alert_priority")

    if alerts.empty:

        st.info("No active inventory alerts.")

        return

    for _, row in alerts.iterrows():

        message = (
            f"{row['product_name']} | "
            f"{row['stockout_risk']} | "
            f"Stock: {int(row['stock_quantity'])} | "
            f"{row['recommended_action']}"
        )

        if row["stockout_risk"] in [
            "Out of Stock",
            "Critical"
        ]:

            st.error(message)

        elif row["stockout_risk"] in [
            "High Risk",
            "Reorder Required"
        ]:

            st.warning(message)

        else:

            st.info(message)


# ==========================================
# INVENTORY REPORT
# ==========================================

def render_inventory_report(df):

    st.subheader("Detailed Inventory Intelligence Report")

    columns = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "average_daily_demand",
        "dynamic_safety_stock",
        "dynamic_reorder_point",
        "inventory_days_remaining",
        "estimated_stockout_date",
        "stockout_risk",
        "alert_priority",
        "recommended_action"
    ]

    st.dataframe(
        df[columns].round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Inventory Optimization Report",
        data=df.to_csv(index=False),
        file_name="inventory_optimization_report.csv",
        mime="text/csv",
        key="optimization_download"
    )


# ==========================================
# MAIN DASHBOARD PAGE
# ==========================================

def render_inventory_optimization():

    st.header("Inventory Optimization Intelligence")

    st.caption(
        "Safety Stock | Replenishment Planning | "
        "Stockout Prediction | Service Level Analysis"
    )

    st.info(
        "Scenario analysis using 90 days of synthetic "
        "demand and an inventory snapshot."
    )

    try:

        inventory, comparison, scenarios = (
            load_reports()
        )

    except (FileNotFoundError, ValueError) as error:

        st.error(
            "Unable to load optimization reports."
        )

        st.code(str(error))

        return

    # Interactive filters

    left, right = st.columns(2)

    with left:

        categories = sorted(
            inventory["category"].dropna().unique()
        )

        selected_categories = st.multiselect(
            "Select Categories",
            options=categories,
            default=categories,
            key="optimization_category_filter"
        )

    with right:

        risks = sorted(
            inventory["stockout_risk"]
            .dropna()
            .unique()
        )

        selected_risks = st.multiselect(
            "Select Risk Levels",
            options=risks,
            default=risks,
            key="optimization_risk_filter"
        )

    filtered = inventory[
        inventory["category"].isin(
            selected_categories
        )
        & inventory["stockout_risk"].isin(
            selected_risks
        )
    ].copy()

    if filtered.empty:

        st.warning(
            "No products match the selected filters."
        )

        return

    product_ids = filtered["product_id"].tolist()

    comparison = comparison[
        comparison["product_id"].isin(product_ids)
    ]

    scenarios = scenarios[
        scenarios["product_id"].isin(product_ids)
    ]

    render_kpis(filtered)

    st.divider()

    render_risk_analysis(filtered)

    st.divider()

    render_policy_comparison(comparison)

    st.divider()

    render_inventory_coverage(filtered)

    st.divider()

    render_stockout_timeline(filtered)

    st.divider()

    render_service_levels(scenarios)

    st.divider()

    render_alerts(filtered)

    st.divider()

    render_inventory_report(filtered)

    st.caption(
        "Inventory Optimization | "
        "Synthetic Demand Scenario | "
        "Decision Support System"
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="Inventory Optimization Intelligence",
        page_icon="📦",
        layout="wide"
    )

    render_inventory_optimization()