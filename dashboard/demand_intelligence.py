"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Demand Forecasting Intelligence Dashboard
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

SIMULATION_DIR = (
    BASE_DIR / "reports" / "simulation"
)

FORECAST_DIR = (
    BASE_DIR / "reports" / "forecast_evaluation"
)


# ==========================================
# CHART FORMATTING
# ==========================================

def format_chart(fig, height=420):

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

    return fig


def show_chart(fig, key, height=420):

    st.plotly_chart(
        format_chart(fig, height),
        use_container_width=True,
        key=key
    )


# ==========================================
# LOAD REPORTS
# ==========================================

def load_reports():

    historical = pd.read_csv(
        SIMULATION_DIR / "simulated_daily_demand.csv",
        parse_dates=["order_date"]
    )

    forecast = pd.read_csv(
        FORECAST_DIR / "future_demand_forecast.csv",
        parse_dates=["forecast_date"]
    )

    actual = pd.read_csv(
        FORECAST_DIR / "actual_vs_predicted.csv",
        parse_dates=["order_date"]
    )

    performance = pd.read_csv(
        FORECAST_DIR / "product_performance.csv"
    )

    return historical, forecast, actual, performance


# ==========================================
# EXECUTIVE KPI CARDS
# ==========================================

def render_kpis(historical, forecast, actual):

    daily = (
        historical.groupby("order_date")
        ["daily_demand"]
        .sum()
    )

    future_daily = (
        forecast.groupby("forecast_date")
        ["predicted_demand"]
        .sum()
        .sort_index()
    )

    total_actual = actual["actual_demand"].sum()

    absolute_error = (
        actual["actual_demand"]
        - actual["predicted_demand"]
    ).abs()

    mae = absolute_error.mean()

    wape = (
        absolute_error.sum()
        / total_actual * 100
        if total_actual > 0
        else None
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Historical Demand",
        f"{daily.sum():,.0f}"
    )

    c2.metric(
        "Average Daily Demand",
        f"{daily.mean():,.1f}"
    )

    c3.metric(
        "Products",
        historical["product_id"].nunique()
    )

    c4.metric(
        "History Days",
        historical["order_date"].nunique()
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "7-Day Forecast",
        f"{future_daily.head(7).sum():,.0f}"
    )

    c6.metric(
        "14-Day Forecast",
        f"{future_daily.head(14).sum():,.0f}"
    )

    c7.metric(
        "30-Day Forecast",
        f"{future_daily.sum():,.0f}"
    )

    c8.metric(
        "Test WAPE",
        f"{wape:.2f}%"
        if wape is not None
        else "N/A"
    )

    st.caption(
        f"Independent test MAE: {mae:.3f} units "
        "per product-day."
    )


# ==========================================
# HISTORICAL AND FUTURE DEMAND
# ==========================================

def render_demand_trend(historical, forecast):

    st.subheader("Demand Trend and Future Forecast")

    daily = (
        historical.groupby(
            "order_date",
            as_index=False
        )["daily_demand"]
        .sum()
        .sort_values("order_date")
    )

    daily["moving_average"] = (
        daily["daily_demand"]
        .rolling(7, min_periods=1)
        .mean()
    )

    future = (
        forecast.groupby(
            "forecast_date",
            as_index=False
        )["predicted_demand"]
        .sum()
        .sort_values("forecast_date")
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daily["order_date"],
            y=daily["daily_demand"],
            name="Historical Demand",
            mode="lines",
            line=dict(
                color="#38BDF8",
                width=2
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=daily["order_date"],
            y=daily["moving_average"],
            name="7-Day Moving Average",
            mode="lines",
            line=dict(
                color="#22C55E",
                width=3
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=future["forecast_date"],
            y=future["predicted_demand"],
            name="Forecast Demand",
            mode="lines",
            line=dict(
                color="#F59E0B",
                width=3,
                dash="dash"
            )
        )
    )

    fig.add_vrect(
        x0=future["forecast_date"].min(),
        x1=future["forecast_date"].max(),
        fillcolor="#F59E0B",
        opacity=0.07,
        line_width=0
    )

    fig.update_layout(
        title="90-Day Historical Demand and 30-Day Forecast",
        xaxis_title="Date",
        yaxis_title="Demand Units",
        hovermode="x unified"
    )

    show_chart(
        fig,
        "demand_historical_forecast",
        500
    )


# ==========================================
# ACTUAL VS PREDICTED DEMAND
# ==========================================

def render_accuracy_trend(actual):

    st.subheader("Forecast Accuracy Monitoring")

    daily = (
        actual.groupby(
            "order_date",
            as_index=False
        )
        .agg(
            actual_demand=(
                "actual_demand",
                "sum"
            ),
            predicted_demand=(
                "predicted_demand",
                "sum"
            ),
            baseline_demand=(
                "baseline_demand",
                "sum"
            )
        )
    )

    fig = go.Figure()

    for column, label, color in [

        ("actual_demand", "Actual Demand", "#22C55E"),

        ("predicted_demand", "Predicted Demand", "#38BDF8"),

        ("baseline_demand", "Naive Baseline", "#F59E0B")
    ]:

        fig.add_trace(
            go.Scatter(
                x=daily["order_date"],
                y=daily[column],
                mode="lines+markers",
                name=label,
                line=dict(
                    color=color,
                    width=2
                )
            )
        )

    fig.update_layout(
        title="Actual vs Predicted Demand — Test Period",
        xaxis_title="Date",
        yaxis_title="Units",
        hovermode="x unified"
    )

    show_chart(
        fig,
        "demand_actual_predicted"
    )


# ==========================================
# PRODUCT FORECAST ANALYSIS
# ==========================================

def render_product_forecast(forecast):

    st.subheader("Product-Level Demand Intelligence")

    forecast = forecast.sort_values(
        "forecast_date"
    ).copy()

    forecast["forecast_day"] = (
        forecast.groupby("product_id")
        .cumcount() + 1
    )

    comparison = []

    for product_id, group in forecast.groupby(
        "product_id"
    ):

        comparison.append({

            "Product ID": product_id,

            "Product": group[
                "product_name"
            ].iloc[0],

            "7 Days": group.loc[
                group["forecast_day"] <= 7,
                "predicted_demand"
            ].sum(),

            "14 Days": group.loc[
                group["forecast_day"] <= 14,
                "predicted_demand"
            ].sum(),

            "30 Days": group[
                "predicted_demand"
            ].sum(),

            "Selected Model": group[
                "selected_model"
            ].iloc[0]
        })

    comparison = pd.DataFrame(
        comparison
    ).sort_values(
        "30 Days",
        ascending=False
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            comparison.sort_values("30 Days"),
            x="30 Days",
            y="Product",
            orientation="h",
            color="30 Days",
            color_continuous_scale="Blues",
            title="Forecast Demand by Product"
        )

        show_chart(
            fig,
            "demand_product_ranking"
        )

    with right:

        fig = px.pie(
            comparison,
            names="Product",
            values="30 Days",
            hole=0.55,
            title="Forecast Demand Distribution"
        )

        show_chart(
            fig,
            "demand_product_distribution"
        )

    fig = px.bar(
        comparison,
        x="Product",
        y=[
            "7 Days",
            "14 Days",
            "30 Days"
        ],
        barmode="group",
        color_discrete_sequence=[
            "#22C55E",
            "#38BDF8",
            "#F59E0B"
        ],
        title="Cumulative Forecast Horizon Comparison"
    )

    fig.update_layout(
        yaxis_title="Forecast Units"
    )

    show_chart(
        fig,
        "demand_horizon_comparison"
    )

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Product Forecast Report",
        data=comparison.to_csv(index=False),
        file_name="product_forecast_report.csv",
        mime="text/csv",
        key="demand_download_product"
    )


# ==========================================
# DEMAND SEASONALITY
# ==========================================

def render_seasonality(historical):

    st.subheader("Weekly Demand and Seasonality")

    df = historical.copy()

    df["weekday"] = (
        df["order_date"].dt.day_name()
    )

    weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    daily = (
        df.groupby(
            ["order_date", "weekday"],
            as_index=False
        )["daily_demand"]
        .sum()
    )

    weekday = (
        daily.groupby(
            "weekday",
            as_index=False
        )["daily_demand"]
        .mean()
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            weekday,
            x="weekday",
            y="daily_demand",
            category_orders={
                "weekday": weekday_order
            },
            color="daily_demand",
            color_continuous_scale="Teal",
            title="Average Demand by Weekday"
        )

        fig.update_layout(
            xaxis_title="Day",
            yaxis_title="Average Units"
        )

        show_chart(
            fig,
            "demand_weekday"
        )

    with right:

        heatmap = df.pivot_table(
            index="product_name",
            columns="weekday",
            values="daily_demand",
            aggfunc="mean"
        )

        heatmap = heatmap.reindex(
            columns=weekday_order
        )

        fig = px.imshow(
            heatmap,
            color_continuous_scale="Blues",
            aspect="auto",
            text_auto=".1f",
            title="Product Demand Heatmap"
        )

        show_chart(
            fig,
            "demand_heatmap"
        )


# ==========================================
# FORECAST PERFORMANCE TABLE
# ==========================================

def render_performance(performance):

    st.subheader("Product Forecast Performance")

    st.dataframe(
        performance.round(3),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Model Performance",
        data=performance.to_csv(index=False),
        file_name="forecast_performance.csv",
        mime="text/csv",
        key="demand_download_performance"
    )


# ==========================================
# AUTOMATED BUSINESS INSIGHTS
# ==========================================

def render_insights(forecast, actual):

    st.subheader("Automated Business Insights")

    product_demand = (
        forecast.groupby(
            "product_name"
        )["predicted_demand"]
        .sum()
        .sort_values(ascending=False)
    )

    highest = product_demand.index[0]

    highest_units = product_demand.iloc[0]

    actual_total = actual["actual_demand"].sum()

    predicted_total = actual[
        "predicted_demand"
    ].sum()

    difference = predicted_total - actual_total

    st.success(
        f"Highest forecast demand: {highest} "
        f"with {highest_units:,.0f} projected units."
    )

    if difference < 0:

        st.warning(
            f"Historical underforecasting detected: "
            f"{abs(difference):,.1f} units across "
            "the selected test records."
        )

    elif difference > 0:

        st.info(
            f"Historical overforecasting detected: "
            f"{difference:,.1f} units."
        )

    else:

        st.info(
            "Total forecast demand equals "
            "total observed test demand."
        )

    model_mae = (
        actual["actual_demand"]
        - actual["predicted_demand"]
    ).abs().mean()

    baseline_mae = (
        actual["actual_demand"]
        - actual["baseline_demand"]
    ).abs().mean()

    if baseline_mae > 0:

        improvement = (
            (baseline_mae - model_mae)
            / baseline_mae * 100
        )

        if improvement > 0:

            st.success(
                f"Model selection reduced MAE by "
                f"{improvement:.2f}% versus "
                "the naive benchmark."
            )

        else:

            st.warning(
                "The selected models did not improve "
                "on the naive benchmark for this selection."
            )


# ==========================================
# MAIN DASHBOARD PAGE
# ==========================================

def render_demand_intelligence():

    st.header(
        "Demand Forecasting Intelligence"
    )

    st.caption(
        "Demand Planning | Forecast Evaluation | "
        "Product Intelligence"
    )

    st.info(
        "Simulation environment using 90 days "
        "of synthetic product demand."
    )

    try:

        historical, forecast, actual, performance = (
            load_reports()
        )

    except (FileNotFoundError, ValueError) as error:

        st.error(
            "Unable to load forecasting reports."
        )

        st.code(str(error))

        return

    # Product filters

    product_options = sorted(
        historical["product_name"].unique().tolist()
    )

    selected = st.multiselect(
        "Select Products",
        options=product_options,
        default=product_options,
        key="demand_product_filter"
    )

    if not selected:

        st.warning(
            "Please select at least one product."
        )

        return

    historical = historical[
        historical["product_name"].isin(selected)
    ]

    forecast = forecast[
        forecast["product_name"].isin(selected)
    ]

    actual = actual[
        actual["product_name"].isin(selected)
    ]

    performance = performance[
        performance["product_name"].isin(selected)
    ]

    if any(
        df.empty
        for df in [
            historical,
            forecast,
            actual,
            performance
        ]
    ):

        st.warning(
            "No matching data available."
        )

        return

    render_kpis(
        historical,
        forecast,
        actual
    )

    st.divider()

    render_demand_trend(
        historical,
        forecast
    )

    st.divider()

    render_accuracy_trend(actual)

    st.divider()

    render_product_forecast(forecast)

    st.divider()

    render_seasonality(historical)

    st.divider()

    render_performance(performance)

    st.divider()

    render_insights(
        forecast,
        actual
    )

    st.caption(
        "Synthetic demand scenario | "
        "30-day independent test period | "
        "30-day future forecast"
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="Demand Forecasting Intelligence",
        page_icon="📈",
        layout="wide"
    )

    render_demand_intelligence()