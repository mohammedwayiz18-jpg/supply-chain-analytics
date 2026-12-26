import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Supply Chain Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"

# Sidebar navigation
st.sidebar.title("📦 Supply Chain Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Logistics Performance",
        "Product Analytics",
        "Demand Forecasting",
        "Inventory Optimization"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Supply Chain Analytics and Optimization")
st.sidebar.caption("Python | PostgreSQL | Power BI | Streamlit")

# Load report data
@st.cache_data
def load_data(filename):
    return pd.read_csv(REPORTS_DIR / filename)

# Main dashboard
st.title("📦 Supply Chain Analytics and Optimization")

st.markdown(
    "Business Intelligence | Predictive Analytics | Inventory Optimization"
)

st.divider()

# Executive Overview
if page == "Executive Overview":

    st.header("Executive Overview")

    kpi = load_data("executive_kpis.csv").iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"${kpi['total_revenue']:,.2f}"
    )

    col2.metric(
        "Total Profit",
        f"${kpi['total_profit']:,.2f}"
    )

    col3.metric(
        "Total Orders",
        f"{kpi['total_orders']:,.0f}"
    )

    col4.metric(
        "Total Customers",
        f"{kpi['total_customers']:,.0f}"
    )

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Units Sold",
        f"{kpi['total_units_sold']:,.0f}"
    )

    col6.metric(
        "Profit Margin",
        f"{kpi['profit_margin_pct']:.2f}%"
    )

    col7.metric(
        "Late Delivery Rate",
        f"{kpi['late_delivery_rate_pct']:.2f}%"
    )

    col8.metric(
        "Average Order Value",
        f"${kpi['total_revenue'] / kpi['total_orders']:,.2f}"
    )

    st.divider()

    monthly = load_data("monthly_performance.csv")
    monthly["month"] = pd.to_datetime(monthly["month"])
    monthly = monthly.sort_values("month")

    st.subheader("Monthly Revenue and Profit")

    fig = px.line(
        monthly,
        x="month",
        y=["revenue", "profit"],
        markers=True,
        template="plotly_dark",
        color_discrete_sequence=["#38BDF8", "#2DD4BF"]
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Amount",
        legend_title="Financial Metrics",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Operational Performance")

    left, right = st.columns(2)

    with left:
        fig_orders = px.bar(
            monthly,
            x="month",
            y="total_orders",
            title="Monthly Order Volume",
            template="plotly_dark",
            color_discrete_sequence=["#38BDF8"]
        )

        st.plotly_chart(
            fig_orders,
            use_container_width=True
        )

    with right:
        fig_late = px.line(
            monthly,
            x="month",
            y="late_delivery_rate_pct",
            title="Late Delivery Rate Trend (%)",
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#FB923C"]
        )

        st.plotly_chart(
            fig_late,
            use_container_width=True
        )

    with st.expander("View Monthly Performance Data"):
        st.dataframe(monthly)
    st.header("Executive Overview")
    st.dataframe(load_data("executive_kpis.csv"))

    st.subheader("Monthly Performance")
    st.dataframe(load_data("monthly_performance.csv"))

# Logistics Performance
elif page == "Logistics Performance":

    st.header("🚚 Logistics Performance")

    shipping = load_data("shipping_performance.csv")

    # Shipping mode filter
    selected_modes = st.multiselect(
        "Select Shipping Mode",
        options=shipping["shipping_mode"].unique(),
        default=shipping["shipping_mode"].unique().tolist()
    )

    filtered = shipping[
        shipping["shipping_mode"].isin(selected_modes)
    ]

    if filtered.empty:
        st.warning("Please select a shipping mode.")
    else:
        left, right = st.columns(2)

        with left:
            fig = px.bar(
                filtered,
                x="shipping_mode",
                y="late_delivery_rate_pct",
                color="shipping_mode",
                title="Late Delivery Rate by Shipping Mode",
                template="plotly_dark",
                text_auto=".2f"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Shipping Mode",
                yaxis_title="Late Delivery Rate (%)"
            )

            st.plotly_chart(fig, use_container_width=True)

        with right:
            fig = px.bar(
                filtered,
                x="shipping_mode",
                y="total_order_items",
                color="shipping_mode",
                title="Order Item Volume by Shipping Mode",
                template="plotly_dark",
                text_auto=True
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Shipping Mode",
                yaxis_title="Total Order Items"
            )
            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # Dynamic business insight
        worst = filtered.loc[
            filtered["late_delivery_rate_pct"].idxmax()
        ]

        st.warning(
            f"Delivery Risk: {worst['shipping_mode']} "
            f"has the highest late delivery rate among "
            f"selected modes at "
            f"{worst['late_delivery_rate_pct']:.2f}%."
        )

        st.subheader("Shipping Performance Details")
        st.dataframe(filtered, use_container_width=True)

# Product Analytics
elif page == "Product Analytics":

    st.header("📊 Product and Category Analytics")

    category = load_data("category_performance.csv")

    # Interactive Top N filter
    top_n = st.slider(
        "Number of Categories to Display",
        min_value=1,
        max_value=max(2, len(category)),
        value=min(10, len(category)) or 1
    )

    top_revenue = category.nlargest(top_n, "revenue")
    top_profit = category.nlargest(top_n, "profit")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            top_revenue,
            x="revenue",
            y="category_name",
            orientation="h",
            title="Top Categories by Revenue",
            template="plotly_dark",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_layout(
            yaxis=dict(autorange="reversed")
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.bar(
            top_profit,
            x="profit",
            y="category_name",
            orientation="h",
            title="Top Categories by Profit",
            template="plotly_dark",
            color_discrete_sequence=["#2DD4BF"]
        )

        fig.update_layout(
            yaxis=dict(autorange="reversed")
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Revenue vs Profit Analysis")

    fig = px.scatter(
        category,
        x="revenue",
        y="profit",
        color="category_name",
        hover_name="category_name",
        template="plotly_dark",
        title="Category Profitability Analysis"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Loss-Making Categories")

    losses = category[category["profit"] < 0]

    if losses.empty:
        st.success("No loss-making categories identified.")
    else:
        st.warning(
            f"{len(losses)} loss-making category rows identified."
        )

        st.dataframe(losses, use_container_width=True)

    st.subheader("Category Performance Details")

    st.dataframe(category, use_container_width=True)

# Demand Forecasting
elif page == "Demand Forecasting":

    st.header("📈 Demand Forecasting")

    st.info(
        "Forecasts represent future periods relative "
        "to the historical dataset."
    )

    forecast = load_data("demand_forecast.csv")
    metrics = load_data("forecast_model_metrics.csv")

    # Standardize column names
    forecast.columns = forecast.columns.str.strip().str.lower()
    metrics.columns = metrics.columns.str.strip().str.lower()

    # Model performance cards
    if {"model", "mae", "rmse"}.issubset(metrics.columns):

        best = metrics.loc[metrics["mae"].idxmin()]

        col1, col2, col3 = st.columns(3)

        col1.metric("Best Model by MAE", str(best["model"]))
        col2.metric("MAE", f"{best['mae']:,.2f}")
        col3.metric("RMSE", f"{best['rmse']:,.2f}")

        st.subheader("Forecast Model Comparison")

        fig = px.bar(
            metrics,
            x="model",
            y=["mae", "rmse"],
            barmode="group",
            template="plotly_dark",
            color_discrete_sequence=["#38BDF8", "#2DD4BF"]
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Lower MAE and RMSE indicate better "
            "forecast accuracy on the same test data."
        )

    else:
        st.warning("Check the model metrics column names.")

    # Detect forecast columns
    date_col = next(
        (c for c in ["month", "date", "forecast_month", "ds"]
         if c in forecast.columns),
        None
    )

    demand_col = next(
        (c for c in [
            "forecasted_demand",
            "forecast_demand",
            "forecast_units",
            "forecast",
            "predicted_demand",
            "predicted_units",
            "yhat"
        ] if c in forecast.columns),
        None
    )

    st.subheader("Demand Forecast Trend")

    if date_col and demand_col:

        forecast[date_col] = pd.to_datetime(
            forecast[date_col]
        )

        forecast = forecast.sort_values(date_col)

        fig = px.line(
            forecast,
            x=date_col,
            y=demand_col,
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_layout(
            xaxis_title="Forecast Month",
            yaxis_title="Forecast Demand"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning(
            "Forecast columns not detected: "
            + ", ".join(forecast.columns)
        )

    st.subheader("Forecast Data")
    st.dataframe(forecast, use_container_width=True)

    st.subheader("Model Performance Details")
    st.dataframe(metrics, use_container_width=True)

    st.download_button(
        label="Download Demand Forecast",
        data=forecast.to_csv(index=False),
        file_name="demand_forecast.csv",
        mime="text/csv"
    )
    st.header("Demand Forecasting")

    st.info("Forecasts are based on historical demand data.")

    st.subheader("Demand Forecast")
    st.dataframe(load_data("demand_forecast.csv"))

    st.subheader("Model Performance")
    st.dataframe(load_data("forecast_model_metrics.csv"))

# Inventory Optimization
elif page == "Inventory Optimization":

    st.header("📦 Inventory Optimization")

    st.info(
        "Inventory recommendations are based on simulated "
        "stock levels, a 95% target service level, "
        "7-day lead time and 7-day review period."
    )

    inventory = load_data("inventory_optimization.csv")
    abc = load_data("abc_analysis.csv")

    inventory.columns = inventory.columns.str.strip().str.lower()
    abc.columns = abc.columns.str.strip().str.lower()

    # Detect product column
    product_col = next(
        (c for c in ["product_name", "product_id"]
         if c in inventory.columns),
        None
    )

    # Detect replenishment column
    replenishment_col = next(
        (c for c in [
            "recommended_order_qty",
            "recommended_order_quantity",
            "recommended_reorder_qty",
            "recommended_replenishment",
            "replenishment_qty",
            "reorder_quantity",
            "order_qty"
        ] if c in inventory.columns),
        None
    )

    # KPI cards
    col1, col2, col3, col4 = st.columns(4)

    if "product_id" in inventory.columns:
        col1.metric(
            "Products Analyzed",
            inventory["product_id"].nunique()
        )

    if "safety_stock" in inventory.columns:
        col2.metric(
            "Total Safety Stock",
            f"{inventory['safety_stock'].sum():,.0f}"
        )

    if "reorder_point" in inventory.columns:
        col3.metric(
            "Total Reorder Point",
            f"{inventory['reorder_point'].sum():,.0f}"
        )

    if replenishment_col:
        col4.metric(
            "Recommended Replenishment",
            f"{inventory[replenishment_col].sum():,.0f}"
        )
    else:
        col4.metric("Recommended Replenishment", "N/A")

    st.divider()

    # ABC classification
    st.subheader("ABC Inventory Classification")

    abc_col = next(
        (c for c in ["abc_class", "abc_category", "abc"]
         if c in abc.columns),
        None
    )

    if abc_col:

        if "product_id" in abc.columns:
            abc_counts = (
                abc.groupby(abc_col)["product_id"]
                .nunique()
                .reset_index(name="products")
            )
        else:
            abc_counts = (
                abc.groupby(abc_col)
                .size()
                .reset_index(name="products")
            )

        fig = px.pie(
            abc_counts,
            names=abc_col,
            values="products",
            hole=0.5,
            template="plotly_dark",
            color_discrete_sequence=[
                "#38BDF8", "#2DD4BF", "#FB923C"
            ]
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning("ABC classification column not detected.")

    # Safety stock and reorder point
    if product_col and {
        "safety_stock", "reorder_point"
    }.issubset(inventory.columns):

        st.subheader("Safety Stock vs Reorder Point")

        top_stock = inventory.nlargest(
            10, "reorder_point"
        )

        fig = px.bar(
            top_stock,
            x=product_col,
            y=["safety_stock", "reorder_point"],
            barmode="group",
            template="plotly_dark",
            color_discrete_sequence=[
                "#38BDF8", "#2DD4BF"
            ]
        )

        st.plotly_chart(fig, use_container_width=True)

    # Replenishment recommendations
    st.subheader("Top Replenishment Priorities")

    if product_col and replenishment_col:

        top_replenishment = inventory.nlargest(
            10, replenishment_col
        )

        fig = px.bar(
            top_replenishment,
            x=replenishment_col,
            y=product_col,
            orientation="h",
            template="plotly_dark",
            color_discrete_sequence=["#FB923C"]
        )

        fig.update_layout(
            yaxis=dict(autorange="reversed")
        )

        st.plotly_chart(fig, use_container_width=True)

        priority = inventory[
            inventory[replenishment_col] > 0
        ]

        st.warning(
            f"{len(priority)} inventory records "
            "require replenishment under the simulation."
        )

    else:
        st.warning(
            "Replenishment column not detected. "
            "Available columns: "
            + ", ".join(inventory.columns)
        )

    st.subheader("Inventory Decision Table")

    st.dataframe(inventory, use_container_width=True)

    st.download_button(
        label="Download Inventory Recommendations",
        data=inventory.to_csv(index=False),
        file_name="inventory_recommendations.csv",
        mime="text/csv"
    )

    with st.expander("View ABC Analysis Data"):
        st.dataframe(abc, use_container_width=True)
    st.header("Inventory Optimization")

    st.info("Inventory recommendations use simulated stock levels.")

    st.subheader("Inventory Recommendations")
    st.dataframe(load_data("inventory_optimization.csv"))

    st.subheader("ABC Classification")
    st.dataframe(load_data("abc_analysis.csv"))

# Footer
st.divider()
st.caption("Supply Chain Analytics and Optimization | Data Analytics Portfolio Project")