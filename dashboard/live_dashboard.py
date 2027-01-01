
"""
Real-Time Supply Chain Control Tower
Version 2.0
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from sqlalchemy import text


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from api.database import engine


# PAGE CONFIGURATION

st.set_page_config(
    page_title="Supply Chain Control Tower",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# CUSTOM DASHBOARD DESIGN

st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #F8FAFC;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stMetric"] {
        background-color: #111827;
        border: 1px solid #253247;
        border-radius: 12px;
        padding: 18px;
    }

    [data-testid="stMetricValue"] {
        color: #38BDF8;
    }

    h1, h2, h3 {
        color: #F8FAFC;
    }

    .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)


# DATABASE QUERY FUNCTION

def load_data(query):

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection
        )


# SIDEBAR

with st.sidebar:

    st.title("CONTROL TOWER")

    st.caption("Supply Chain Intelligence v2.0")

    st.divider()

    st.subheader("Dashboard Controls")

    auto_refresh = st.toggle(
        "Enable auto-refresh",
        value=True
    )

    refresh_interval = st.selectbox(
        "Refresh interval",
        [5, 10, 15, 30, 60],
        index=1,
        format_func=lambda x: f"{x} seconds"
    )

    st.button(
        "Refresh now",
        use_container_width=True
    )

    st.divider()

    st.subheader("Technology Stack")

    st.markdown("""
    - Python
    - FastAPI
    - Neon PostgreSQL
    - SQLAlchemy
    - Streamlit
    - Plotly
    """)

    st.divider()

    st.info(
        "Data source: Synthetic live "
        "supply chain transactions."
    )


# HEADER

st.title("Real-Time Supply Chain Control Tower")

st.caption(
    "Operational Intelligence | Live Analytics | "
    "Cloud PostgreSQL | Version 2.0"
)


# CHART FORMATTING

def format_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=350,
        margin=dict(l=25, r=25, t=50, b=25),
        legend_title_text=""
    )

    return fig


# AUTOMATIC DASHBOARD REFRESH

@st.fragment(
    run_every=refresh_interval if auto_refresh else None
)
def render_dashboard():

    try:

        kpi_df = load_data("""
            SELECT *
            FROM realtime.vw_live_kpis
        """)

        trends = load_data("""
            SELECT *
            FROM realtime.vw_live_minute_trends
            ORDER BY time_bucket
        """)

        products = load_data("""
            SELECT *
            FROM realtime.vw_live_products
            ORDER BY total_revenue DESC
        """)

        categories = load_data("""
            SELECT *
            FROM realtime.vw_live_categories
            ORDER BY total_revenue DESC
        """)

        regions = load_data("""
            SELECT *
            FROM realtime.vw_live_regions
            ORDER BY total_revenue DESC
        """)

        shipping = load_data("""
            SELECT *
            FROM realtime.vw_live_shipping
        """)

        events = load_data("""
            SELECT *
            FROM realtime.vw_event_monitor
        """)

        transactions = load_data("""
            SELECT *
            FROM realtime.vw_recent_transactions
            ORDER BY order_timestamp DESC
        """)

    except Exception:

        st.error(
            "Unable to retrieve cloud database data. "
            "Check your connection and SQL views."
        )

        return

    st.success("Cloud database connected")

    st.caption(
        "Last refreshed: "
        + datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )
    )

    kpi = kpi_df.iloc[0]

    # EXECUTIVE KPI CARDS

    st.subheader("Executive Performance Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Orders",
        f"{int(kpi['total_orders']):,}"
    )

    c2.metric(
        "Total Revenue",
        f"${kpi['total_revenue']:,.2f}"
    )

    c3.metric(
        "Gross Profit",
        f"${kpi['total_profit']:,.2f}"
    )

    c4.metric(
        "Profit Margin",
        f"{kpi['profit_margin']:.2f}%"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Total Customers",
        f"{int(kpi['total_customers']):,}"
    )

    c6.metric(
        "Units Ordered",
        f"{int(kpi['total_units']):,}"
    )

    c7.metric(
        "Average Order Value",
        f"${kpi['average_order_value']:,.2f}"
    )

    c8.metric(
        "Processed Events",
        f"{int(events.iloc[0]['processed_events']):,}"
    )

    st.divider()

    # LIVE REVENUE AND PROFIT TRENDS

    st.subheader("Live Financial Performance")

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=trends["time_bucket"],
            y=trends["total_revenue"],
            name="Revenue",
            mode="lines+markers",
            line=dict(color="#38BDF8", width=3),
            fill="tozeroy"
        ))

        fig.add_trace(go.Scatter(
            x=trends["time_bucket"],
            y=trends["total_profit"],
            name="Gross Profit",
            mode="lines+markers",
            line=dict(color="#22C55E", width=3)
        ))

        fig.update_layout(
            title="Revenue and Profit per Minute",
            xaxis_title="Time",
            yaxis_title="Value ($)"
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.bar(
            trends,
            x="time_bucket",
            y="total_orders",
            title="Order Volume per Minute",
            color_discrete_sequence=["#8B5CF6"]
        )

        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Orders"
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    # PRODUCT ANALYTICS

    st.subheader("Product and Category Intelligence")

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            products.head(10).sort_values(
                "total_revenue"
            ),
            x="total_revenue",
            y="product_name",
            orientation="h",
            color="total_revenue",
            color_continuous_scale="Blues",
            title="Top Products by Revenue"
        )

        fig.update_layout(
            xaxis_title="Revenue ($)",
            yaxis_title=""
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.pie(
            categories,
            names="category",
            values="total_revenue",
            hole=0.55,
            title="Revenue by Category",
            color_discrete_sequence=[
                "#38BDF8",
                "#22C55E",
                "#8B5CF6",
                "#F59E0B"
            ]
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    # REGIONAL AND SHIPPING ANALYTICS

    st.subheader("Global Operations Intelligence")

    left, right = st.columns(2)

    with left:

        fig = px.choropleth(
            regions,
            locations="country",
            locationmode="country names",
            color="total_revenue",
            hover_name="country",
            hover_data=["total_orders", "total_profit"],
            color_continuous_scale="Blues",
            title="Global Revenue Distribution"
        )

        fig.update_geos(
            bgcolor="#111827",
            showframe=False
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    with right:

        fig = px.pie(
            shipping,
            names="shipping_mode",
            values="total_orders",
            hole=0.55,
            title="Shipping Mode Distribution"
        )

        st.plotly_chart(
            format_chart(fig),
            use_container_width=True
        )

    # PIPELINE MONITORING

    st.subheader("Transaction Processing Monitor")

    event = events.iloc[0]

    p1, p2, p3, p4 = st.columns(4)

    p1.metric(
        "Recorded Events",
        int(event["total_events"])
    )

    p2.metric(
        "Processed Events",
        int(event["processed_events"])
    )

    p3.metric(
        "Recorded Failed Events",
        int(event["failed_events"])
    )

    p4.metric(
        "Recorded Processing Rate",
        f"{event['processing_success_rate']:.2f}%"
    )

    st.caption(
        "Rolled-back and unacknowledged events "
        "may not appear in this database monitor."
    )

    st.divider()

    # LIVE TRANSACTION FEED

    st.subheader("Live Transaction Feed")

    st.caption("Latest 50 stored customer orders")

    st.dataframe(
        transactions,
        use_container_width=True,
        hide_index=True,
        column_config={
            "revenue": st.column_config.NumberColumn(
                "Revenue",
                format="$%.2f"
            ),
            "profit": st.column_config.NumberColumn(
                "Gross Profit",
                format="$%.2f"
            )
        }
    )

    st.download_button(
        label="Download Latest Transactions",
        data=transactions.to_csv(index=False),
        file_name="live_transactions.csv",
        mime="text/csv"
    )


render_dashboard()

st.divider()

st.caption(
    "Supply Chain Analytics and Optimization | "
    "Developed by Kattubadi Mohammed Wayiz | "
    "Version 2.0"
)
