"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Procurement Intelligence Dashboard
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
    BASE_DIR / "reports" / "procurement"
)

PRIORITY_COLORS = {

    "P0 - Manual Review": "#A855F7",
    "P1 - Emergency": "#DC2626",
    "P2 - Critical": "#F97316",
    "P3 - Urgent": "#F59E0B",
    "P4 - Standard Purchase": "#38BDF8",
    "P5 - Monitor": "#22C55E",
    "P6 - Normal": "#64748B"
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
# LOAD PROCUREMENT DATA
# ==========================================

def load_procurement_data():

    df = pd.read_csv(
        REPORT_DIR / "purchase_recommendations.csv"
    )

    required = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "target_inventory",
        "recommended_purchase_units",
        "projected_inventory",
        "procurement_priority",
        "lead_time_days",
        "recommended_action",
        "current_inventory_days",
        "projected_inventory_days",
        "purchase_status"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:

        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df.empty:

        raise ValueError(
            "Procurement report is empty."
        )

    return df


# ==========================================
# EXECUTIVE PROCUREMENT KPIs
# ==========================================

def render_procurement_kpis(df):

    current = df["stock_quantity"].sum()

    purchase = df[
        "recommended_purchase_units"
    ].sum()

    projected = df["projected_inventory"].sum()

    increase = (
        purchase / current * 100
        if current > 0 else None
    )

    purchase_products = int(
        (df["recommended_purchase_units"] > 0).sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Products",
        df["product_id"].nunique()
    )

    c2.metric(
        "Current Inventory",
        f"{current:,.0f}"
    )

    c3.metric(
        "Recommended Purchase",
        f"{purchase:,.0f}"
    )

    c4.metric(
        "Projected Inventory",
        f"{projected:,.0f}"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Products to Purchase",
        purchase_products
    )

    c6.metric(
        "Emergency Purchases",
        int(
            (
                df["procurement_priority"]
                == "P1 - Emergency"
            ).sum()
        )
    )

    c7.metric(
        "Critical Purchases",
        int(
            (
                df["procurement_priority"]
                == "P2 - Critical"
            ).sum()
        )
    )

    c8.metric(
        "Inventory Increase",
        f"{increase:.2f}%"
        if increase is not None
        else "N/A"
    )

    st.caption(
        "Projected inventory assumes all proposed "
        "purchases arrive before further consumption."
    )


# ==========================================
# PROCUREMENT PRIORITY DISTRIBUTION
# ==========================================

def render_priority_distribution(df):

    st.subheader("Procurement Priority Intelligence")

    left, right = st.columns(2)

    with left:

        priority = (
            df.groupby("procurement_priority")
            .size()
            .reset_index(name="products")
        )

        fig = px.pie(
            priority,
            names="procurement_priority",
            values="products",
            color="procurement_priority",
            color_discrete_map=PRIORITY_COLORS,
            hole=0.60,
            title="Product Priority Distribution"
        )

        fig.update_traces(
            textinfo="percent+value",
            textposition="inside"
        )

        show_chart(
            fig,
            "procurement_priority_donut"
        )

    with right:

        purchases = df[
            df["recommended_purchase_units"] > 0
        ].sort_values(
            "recommended_purchase_units"
        )

        if purchases.empty:

            st.info(
                "No purchase proposals for this selection."
            )

        else:

            fig = px.bar(
                purchases,
                x="recommended_purchase_units",
                y="product_name",
                orientation="h",
                color="procurement_priority",
                color_discrete_map=PRIORITY_COLORS,
                title="Recommended Purchases by Product",
                labels={
                    "recommended_purchase_units": "Units",
                    "product_name": "Product"
                }
            )

            show_chart(
                fig,
                "procurement_product_rank"
            )


# ==========================================
# INVENTORY COMPARISON
# ==========================================

def render_inventory_comparison(df):

    st.subheader("Inventory Replenishment Impact")

    fig = go.Figure()

    for column, label, color in [

        (
            "stock_quantity",
            "Current Inventory",
            "#64748B"
        ),

        (
            "recommended_purchase_units",
            "Purchase Quantity",
            "#F59E0B"
        ),

        (
            "projected_inventory",
            "Projected Inventory",
            "#22C55E"
        )
    ]:

        fig.add_trace(
            go.Bar(
                x=df["product_name"],
                y=df[column],
                name=label,
                marker_color=color
            )
        )

    fig.update_layout(
        title="Current vs Recommended vs Projected Inventory",
        barmode="group",
        xaxis_title="Product",
        yaxis_title="Inventory Units"
    )

    show_chart(
        fig,
        "procurement_inventory_comparison",
        480
    )


# ==========================================
# INVENTORY WATERFALL CHART
# ==========================================

def render_waterfall(df):

    st.subheader("Projected Inventory Movement")

    current = df["stock_quantity"].sum()

    purchases = df[
        df["recommended_purchase_units"] > 0
    ].sort_values(
        "recommended_purchase_units",
        ascending=False
    )

    labels = (
        ["Current Stock"]
        + purchases["product_name"].tolist()
        + ["Projected Stock"]
    )

    values = (
        [current]
        + purchases[
            "recommended_purchase_units"
        ].tolist()
        + [0]
    )

    measures = (
        ["absolute"]
        + ["relative"] * len(purchases)
        + ["total"]
    )

    fig = go.Figure(
        go.Waterfall(

            x=labels,

            y=values,

            measure=measures,

            connector={
                "line": {
                    "color": "#64748B"
                }
            },

            increasing={
                "marker": {
                    "color": "#22C55E"
                }
            },

            totals={
                "marker": {
                    "color": "#38BDF8"
                }
            }
        )
    )

    fig.update_layout(
        title="Inventory Growth Through Proposed Purchases",
        yaxis_title="Units"
    )

    show_chart(
        fig,
        "procurement_waterfall",
        470
    )


# ==========================================
# CATEGORY ANALYSIS
# ==========================================

def render_category_analysis(df):

    st.subheader("Category Procurement Analysis")

    category = (
        df.groupby(
            "category",
            as_index=False
        )
        .agg(

            current_inventory=(
                "stock_quantity",
                "sum"
            ),

            purchase_units=(
                "recommended_purchase_units",
                "sum"
            ),

            projected_inventory=(
                "projected_inventory",
                "sum"
            )
        )
    )

    left, right = st.columns(2)

    with left:

        if category["purchase_units"].sum() > 0:

            fig = px.pie(
                category,
                names="category",
                values="purchase_units",
                hole=0.55,
                title="Purchase Allocation by Category"
            )

            show_chart(
                fig,
                "procurement_category_pie"
            )

        else:

            st.info("No proposed purchase units.")

    with right:

        fig = px.bar(
            category,
            x="category",
            y=[
                "current_inventory",
                "projected_inventory"
            ],
            barmode="group",
            color_discrete_sequence=[
                "#38BDF8",
                "#22C55E"
            ],
            title="Category Inventory Comparison",
            labels={
                "value": "Units",
                "category": "Category"
            }
        )

        show_chart(
            fig,
            "procurement_category_bar"
        )

    st.dataframe(
        category,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# SUPPLIER LEAD TIME
# ==========================================

def render_supplier_analysis(df):

    st.subheader("Supplier Lead Time and Inventory Coverage")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=df["product_name"],
            y=df["current_inventory_days"],
            name="Current Coverage",
            marker_color="#EF4444"
        )
    )

    fig.add_trace(
        go.Bar(
            x=df["product_name"],
            y=df["projected_inventory_days"],
            name="Projected Coverage",
            marker_color="#22C55E"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df["product_name"],
            y=df["lead_time_days"],
            name="Supplier Lead Time",
            mode="lines+markers",
            line=dict(
                color="#F59E0B",
                width=3
            ),
            marker=dict(size=9)
        )
    )

    fig.update_layout(
        title="Inventory Coverage Before and After Procurement",
        barmode="group",
        yaxis_title="Days"
    )

    show_chart(
        fig,
        "procurement_lead_time",
        480
    )

    shortage = df[
        df["current_inventory_days"]
        < df["lead_time_days"]
    ]

    if not shortage.empty:

        st.warning(
            f"{len(shortage)} products may run out "
            "before standard supplier delivery."
        )


# ==========================================
# PROCUREMENT ALERTS
# ==========================================

def render_procurement_alerts(df):

    st.subheader("Priority Purchase Alert Center")

    purchase = df[
        df["recommended_purchase_units"] > 0
    ].sort_values(
        "procurement_priority"
    )

    if purchase.empty:

        st.info(
            "No purchase proposals for this selection."
        )

        return

    for _, row in purchase.iterrows():

        message = (
            f"{row['product_name']} | "
            f"{row['procurement_priority']} | "
            f"Current stock: "
            f"{int(row['stock_quantity'])} | "
            f"Proposed purchase: "
            f"{int(row['recommended_purchase_units'])} units"
        )

        priority = row["procurement_priority"]

        if priority in [
            "P1 - Emergency",
            "P2 - Critical"
        ]:

            st.error(message)

        elif priority == "P3 - Urgent":

            st.warning(message)

        else:

            st.info(message)


# ==========================================
# PURCHASE PROPOSAL REGISTER
# ==========================================

def render_purchase_register(df):

    st.subheader("Purchase Recommendation Register")

    purchases = df[
        df["recommended_purchase_units"] > 0
    ].copy()

    columns = [
        "product_id",
        "product_name",
        "category",
        "stock_quantity",
        "target_inventory",
        "recommended_purchase_units",
        "projected_inventory",
        "lead_time_days",
        "procurement_priority",
        "recommended_action",
        "purchase_status"
    ]

    st.dataframe(
        df[columns],
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:

        st.download_button(
            "Download All Recommendations",
            data=df.to_csv(index=False),
            file_name="procurement_recommendations.csv",
            mime="text/csv",
            key="procurement_download_all"
        )

    with right:

        st.download_button(
            "Download Proposed Purchases",
            data=purchases[columns].to_csv(index=False),
            file_name="proposed_purchases.csv",
            mime="text/csv",
            key="procurement_download_orders",
            disabled=purchases.empty
        )


# ==========================================
# AUTOMATED BUSINESS INSIGHTS
# ==========================================

def render_business_insights(df):

    st.subheader("Automated Procurement Insights")

    purchase = df[
        df["recommended_purchase_units"] > 0
    ]

    if purchase.empty:

        st.info(
            "No replenishment proposed for this selection."
        )

        return

    highest = purchase.sort_values(
        "recommended_purchase_units",
        ascending=False
    ).iloc[0]

    category = (
        purchase.groupby("category")
        ["recommended_purchase_units"]
        .sum()
        .sort_values(ascending=False)
    )

    percentage = len(purchase) / len(df) * 100

    st.info(
        f"{percentage:.1f}% of selected products "
        "require replenishment under this scenario."
    )

    st.warning(
        f"Largest proposed purchase: "
        f"{highest['product_name']} with "
        f"{int(highest['recommended_purchase_units'])} units."
    )

    st.info(
        f"Highest procurement demand category: "
        f"{category.index[0]} with "
        f"{int(category.iloc[0])} units."
    )

    st.success(
        f"Proposed inventory after replenishment: "
        f"{df['projected_inventory'].sum():,.0f} units."
    )


# ==========================================
# MAIN PROCUREMENT DASHBOARD
# ==========================================

def render_procurement_intelligence():

    st.header("Procurement Intelligence")

    st.caption(
        "Purchase Planning | Replenishment Analytics | "
        "Supplier Lead Time | Inventory Management"
    )

    st.info(
        "Synthetic demand scenario. Purchase proposals "
        "are for review only. No orders are submitted."
    )

    try:

        df = load_procurement_data()

    except (FileNotFoundError, ValueError) as error:

        st.error(
            "Unable to load procurement reports."
        )

        st.code(str(error))

        return

    # Interactive filters

    left, right = st.columns(2)

    with left:

        categories = sorted(
            df["category"].dropna().unique()
        )

        selected_categories = st.multiselect(
            "Select Categories",
            options=categories,
            default=categories,
            key="procurement_category_filter"
        )

    with right:

        priorities = sorted(
            df["procurement_priority"]
            .dropna()
            .unique()
        )

        selected_priorities = st.multiselect(
            "Select Purchase Priorities",
            options=priorities,
            default=priorities,
            key="procurement_priority_filter"
        )

    filtered = df[
        df["category"].isin(
            selected_categories
        )
        & df["procurement_priority"].isin(
            selected_priorities
        )
    ].copy()

    if filtered.empty:

        st.warning(
            "No products match the selected filters."
        )

        return

    render_procurement_kpis(filtered)

    st.divider()

    render_priority_distribution(filtered)

    st.divider()

    render_inventory_comparison(filtered)

    st.divider()

    render_waterfall(filtered)

    st.divider()

    render_category_analysis(filtered)

    st.divider()

    render_supplier_analysis(filtered)

    st.divider()

    render_procurement_alerts(filtered)

    st.divider()

    render_purchase_register(filtered)

    st.divider()

    render_business_insights(filtered)

    st.caption(
        "Procurement Intelligence | "
        "7-Day Review Period | "
        "Simulation-Based Decision Support"
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="Procurement Intelligence",
        page_icon="📦",
        layout="wide"
    )

    render_procurement_intelligence()