
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Supply Chain Control Tower
Version 2.0

Modules:
1. Executive Performance
2. Financial Analytics
3. Product Intelligence
4. Global Operations
5. Transaction Monitoring
6. Inventory Intelligence
7. Replenishment Planning
8. Operational Business Alerts
"""

import sys
import logging
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from sqlalchemy import text


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE_DIR))

from api.database import engine
# ==========================================
# ADVANCED ANALYTICS MODULES
# ==========================================

from dashboard.demand_intelligence import (
    render_demand_intelligence
)

from dashboard.inventory_optimization import (
    render_inventory_optimization
)

from dashboard.procurement_intelligence import (
    render_procurement_intelligence
)

from dashboard.forecast_performance import (
    render_forecast_performance
)
from dashboard.automation_monitoring import (
    render_automation_monitoring
)
from dashboard.predictive_analytics import (
    render_predictive_analytics
)
logger = logging.getLogger(__name__)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Supply Chain Control Tower",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# ENTERPRISE DASHBOARD THEME
# ==========================================

def apply_control_tower_theme():

    st.markdown("""
    <style>

    .stApp {
        background-color: #080F1E;
        color: #E2E8F0;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #080F1E;
    }

    [data-testid="stHeader"] {
        background-color: #080F1E;
    }

    .block-container {
        padding-top: 3.5rem;
        padding-bottom: 3rem;
        padding-left: 2.5rem;
        padding-right: 2.5rem;
        max-width: 1800px;
    }

    h1, h2, h3 {
        color: #F8FAFC !important;
        font-weight: 700 !important;
        letter-spacing: -0.4px;
    }

    [data-testid="stSidebar"] {
        background-color: #0D1729;
        border-right: 1px solid #243247;
    }

    [data-testid="stSidebar"] p {
        color: #CBD5E1;
    }

    [data-testid="stSidebar"]
    [role="radiogroup"] {
        gap: 5px;
    }

    [data-testid="stSidebar"]
    [role="radiogroup"] label {
        padding: 10px;
        border-radius: 9px;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebar"]
    [role="radiogroup"] label:hover {
        background-color: #1E293B;
    }

    [data-testid="stSidebar"]
    [role="radiogroup"] label:has(input:checked) {
        background-color: #15335A;
        border-left: 3px solid #38BDF8;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(
            135deg,
            #16263D,
            #101B2D
        );
        border: 1px solid #263B55;
        border-top: 3px solid #38BDF8;
        border-radius: 15px;
        padding: 18px 20px;
        min-height: 125px;
        box-shadow: 0 5px 16px rgba(0,0,0,0.18);
        transition: all 0.2s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: #38BDF8;
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(56,189,248,0.12);
    }

    [data-testid="stMetricLabel"] p {
        color: #A9BBD3 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-size: clamp(1.4rem,2vw,2.3rem) !important;
        font-weight: 700 !important;
    }

    [data-testid="stPlotlyChart"] {
        background-color: #111827;
        border: 1px solid #26354A;
        border-radius: 15px;
        padding: 8px;
        overflow: hidden;
        box-shadow: 0 4px 14px rgba(0,0,0,0.15);
    }

    [data-testid="stMultiSelect"] label p,
    [data-testid="stSelectbox"] label p {
        color: #CBD5E1 !important;
        font-weight: 500 !important;
    }

    div[data-baseweb="select"] > div {
        background-color: #142238;
        border-radius: 10px;
        border-color: #334155;
    }

    span[data-baseweb="tag"] {
        background-color: #164E73 !important;
        color: #E0F2FE !important;
        border-radius: 6px !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        background-color: #1D4ED8;
        color: white;
        border: 1px solid #2563EB;
        border-radius: 9px;
        padding: 10px 18px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background-color: #2563EB;
        border-color: #60A5FA;
        color: white;
    }

    .stButton > button:disabled,
    .stDownloadButton > button:disabled {
        background-color: #334155;
        color: #94A3B8;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #26354A;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
        overflow: hidden;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: #101B2D;
        padding: 7px;
        border-radius: 12px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 16px;
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        background-color: #1E3A5F !important;
        color: #7DD3FC !important;
    }

    [data-testid="stExpander"] {
        background-color: #101B2D;
        border: 1px solid #26354A;
        border-radius: 12px;
    }

    hr {
        border-color: #243247 !important;
        margin-top: 1.5rem !important;
        margin-bottom: 1.5rem !important;
    }

    .control-brand {
        background: linear-gradient(
            135deg,
            #0F2A46,
            #153A5F
        );
        border: 1px solid #245078;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
    }

    .control-brand-title {
        color: #FFFFFF;
        font-size: 21px;
        font-weight: 750;
        letter-spacing: 0.5px;
    }

    .control-brand-subtitle {
        color: #93C5FD;
        font-size: 11px;
        margin-top: 8px;
        letter-spacing: 1.5px;
    }

    .system-banner {
        background: linear-gradient(
            110deg,
            #10223B,
            #102D49
        );
        border: 1px solid #254565;
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 15px;
    }

    .system-title {
        color: #F8FAFC;
        font-size: 26px;
        font-weight: 700;
    }

    .system-subtitle {
        color: #A9BBD3;
        font-size: 14px;
        margin-top: 6px;
    }

    .system-badge {
        background-color: #133C55;
        color: #7DD3FC;
        border: 1px solid #245E80;
        border-radius: 20px;
        padding: 7px 15px;
        font-size: 12px;
        font-weight: 600;
    }

    @media screen and (max-width: 768px) {

        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        [data-testid="stMetric"] {
            min-height: 105px;
            padding: 14px;
        }

        .system-title {
            font-size: 20px;
        }

        .system-banner {
            padding: 16px;
        }
    }

    @media (prefers-reduced-motion: reduce) {

        [data-testid="stMetric"]:hover {
            transform: none;
        }
    }

    </style>
    """, unsafe_allow_html=True)


def control_tower_sidebar():

    st.sidebar.markdown("""
    <div class="control-brand">
        <div class="control-brand-title">
            SUPPLY CHAIN
        </div>
        <div class="control-brand-title">
            CONTROL TOWER
        </div>
        <div class="control-brand-subtitle">
            INTELLIGENCE PLATFORM
        </div>
    </div>
    """, unsafe_allow_html=True)


def control_tower_banner():

    st.markdown("""
    <div class="system-banner">

        <div>
            <div class="system-title">
                Supply Chain Intelligence Platform
            </div>

            <div class="system-subtitle">
                Operations &bull; Forecasting &bull;
                Inventory &bull; Procurement &bull;
                Automation
            </div>
        </div>

        <div class="system-badge">
            ANALYTICS V2.0
        </div>

    </div>
    """, unsafe_allow_html=True)


def control_tower_footer():

    st.divider()

    st.caption(
        "Supply Chain Intelligence Platform v2.0 | "
        "Python | PostgreSQL | Machine Learning | Streamlit"
    )


apply_control_tower_theme()

control_tower_sidebar()

control_tower_banner()




# =====================================================
# PROFESSIONAL DASHBOARD STYLING
# =====================================================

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
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        color: #CBD5E1;
    }

    h1, h2, h3 {
        color: #F8FAFC;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .dashboard-header {
        background: linear-gradient(
            135deg,
            #111827,
            #172554
        );
        border: 1px solid #253247;
        border-radius: 15px;
        padding: 25px;
        margin-bottom: 20px;
    }

    .dashboard-header h1 {
        font-size: 32px;
        margin-bottom: 8px;
    }

    .dashboard-header p {
        color: #94A3B8;
        font-size: 15px;
    }

    .stButton > button {
        border-radius: 8px;
    }

</style>
""", unsafe_allow_html=True)


# =====================================================
# DATABASE QUERY FUNCTION
# =====================================================

def load_data(query):

    with engine.connect() as connection:

        return pd.read_sql(
            text(query),
            connection
        )


# =====================================================
# CHART FORMATTING
# =====================================================

def format_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=height,
        margin=dict(
            l=25,
            r=25,
            t=60,
            b=30
        ),
        legend_title_text="",
        title_font_size=17,
        hoverlabel=dict(
            bgcolor="#1E293B",
            font_color="#FFFFFF"
        )
    )

    return fig


def show_chart(fig, key):

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True,
        key=key
    )


def current_timestamp():

    return datetime.now(
        timezone.utc
    ).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.title("CONTROL TOWER")

    st.caption(
        "Supply Chain Intelligence v2.0"
    )

    st.divider()

    page = st.radio(
    "Navigation",
    [
        "Executive Overview",
        "Product Intelligence",
        "Global Operations",
        "Inventory Intelligence",
        "Operational Alert Center",
        "Pipeline Monitoring",
        "Predictive Shipment Intelligence",
        "Demand Forecasting Intelligence",
        "Inventory Optimization Intelligence",
        "Procurement Intelligence",
        "Forecast Model Performance"
    ],
    key="main_dashboard_navigation"
)

    st.divider()

    st.subheader("Live Dashboard Controls")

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
        "Refresh Now",
        use_container_width=True
    )

    if auto_refresh:

        st.success(
            f"Auto-refresh: {refresh_interval} seconds"
        )

    else:

        st.info(
            "Automatic refresh disabled"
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
    - Pandas
    """)

    st.divider()

    st.info(
        "Data source: Synthetic live supply "
        "chain transactions stored in Neon."
    )

    st.caption(
        "Developed by Kattubadi Mohammed Wayiz"
    )


# =====================================================
# MAIN DASHBOARD HEADER
# =====================================================

st.markdown("""
<div class="dashboard-header">

    <h1>Real-Time Supply Chain Control Tower</h1>

    <p>
        Operational Intelligence |
        Cloud PostgreSQL |
        Live Analytics |
        Version 2.0
    </p>

</div>
""", unsafe_allow_html=True)


# =====================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =====================================================

def executive_overview():

    st.header("Executive Performance Overview")

    kpis = load_data("""
        SELECT *
        FROM realtime.vw_live_kpis
    """)

    trends = load_data("""
        SELECT *
        FROM realtime.vw_live_minute_trends
        ORDER BY time_bucket
    """)

    categories = load_data("""
        SELECT *
        FROM realtime.vw_live_categories
        ORDER BY total_revenue DESC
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

    kpi = kpis.iloc[0]

    # EXECUTIVE KPI CARDS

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

    # LIVE FINANCIAL PERFORMANCE

    st.subheader("Live Financial Performance")

    if trends.empty:

        st.info(
            "Waiting for incoming transactions."
        )

    else:

        left, right = st.columns(2)

        with left:

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=trends["time_bucket"],
                y=trends["total_revenue"],
                name="Revenue",
                mode="lines+markers",
                line=dict(
                    color="#38BDF8",
                    width=3
                ),
                fill="tozeroy"
            ))

            fig.add_trace(go.Scatter(
                x=trends["time_bucket"],
                y=trends["total_profit"],
                name="Gross Profit",
                mode="lines+markers",
                line=dict(
                    color="#22C55E",
                    width=3
                )
            ))

            fig.update_layout(
                title="Revenue and Profit per Minute",
                xaxis_title="Time",
                yaxis_title="Amount ($)"
            )

            show_chart(
                fig,
                "executive_financial"
            )

        with right:

            fig = px.bar(
                trends,
                x="time_bucket",
                y="total_orders",
                title="Order Volume per Minute",
                color_discrete_sequence=[
                    "#8B5CF6"
                ]
            )

            fig.update_layout(
                xaxis_title="Time",
                yaxis_title="Orders"
            )

            show_chart(
                fig,
                "executive_volume"
            )

    # CATEGORY PERFORMANCE

    st.subheader("Revenue by Product Category")

    if not categories.empty:

        fig = px.bar(
            categories,
            x="category",
            y="total_revenue",
            color="category",
            title="Category Revenue Performance"
        )

        fig.update_layout(
            xaxis_title="Category",
            yaxis_title="Revenue ($)"
        )

        show_chart(
            fig,
            "executive_category"
        )

    # TRANSACTION FEED

    st.divider()

    st.subheader("Live Transaction Feed")

    st.caption(
        "Latest 50 stored synthetic customer orders"
    )

    st.dataframe(
        transactions,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Latest Transactions",
        data=transactions.to_csv(index=False),
        file_name="live_transactions.csv",
        mime="text/csv",
        key="executive_download"
    )


# =====================================================
# PAGE 2: PRODUCT INTELLIGENCE
# =====================================================

def product_intelligence():

    st.header("Product and Category Intelligence")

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

    if products.empty:

        st.info(
            "No product transactions available."
        )

        return

    top_product = products.iloc[0]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Products Sold",
        products["product_id"].nunique()
    )

    c2.metric(
        "Top Revenue Product",
        top_product["product_name"]
    )

    c3.metric(
        "Top Product Revenue",
        f"${top_product['total_revenue']:,.2f}"
    )

    st.divider()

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
            title="Top 10 Products by Revenue"
        )

        fig.update_layout(
            xaxis_title="Revenue ($)",
            yaxis_title=""
        )

        show_chart(
            fig,
            "product_revenue"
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
                "#F59E0B",
                "#EF4444"
            ]
        )

        show_chart(
            fig,
            "product_category"
        )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            products.nlargest(
                10,
                "total_profit"
            ),
            x="product_name",
            y="total_profit",
            color="total_profit",
            color_continuous_scale="Greens",
            title="Most Profitable Products"
        )

        show_chart(
            fig,
            "product_profit"
        )

    with right:

        fig = px.scatter(
            products,
            x="total_revenue",
            y="total_profit",
            size="total_units",
            color="category",
            hover_name="product_name",
            title="Product Revenue vs Profit"
        )

        show_chart(
            fig,
            "product_scatter"
        )

    st.subheader("Product Performance Register")

    st.dataframe(
        products,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Product Analytics",
        data=products.to_csv(index=False),
        file_name="product_analytics.csv",
        mime="text/csv",
        key="product_download"
    )


# =====================================================
# PAGE 3: GLOBAL OPERATIONS
# =====================================================

def global_operations():

    st.header("Global Operations Intelligence")

    regions = load_data("""
        SELECT *
        FROM realtime.vw_live_regions
        ORDER BY total_revenue DESC
    """)

    shipping = load_data("""
        SELECT *
        FROM realtime.vw_live_shipping
        ORDER BY total_orders DESC
    """)

    if regions.empty:

        st.info(
            "Waiting for regional transaction data."
        )

        return

    countries = regions.groupby(
        "country",
        as_index=False
    ).agg({
        "total_revenue": "sum",
        "total_profit": "sum",
        "total_orders": "sum"
    })

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Countries Served",
        regions["country"].nunique()
    )

    c2.metric(
        "Active Regions",
        regions["region"].nunique()
    )

    c3.metric(
        "Shipping Modes",
        shipping["shipping_mode"].nunique()
    )

    st.divider()

    fig = px.choropleth(
        countries,
        locations="country",
        locationmode="country names",
        color="total_revenue",
        hover_name="country",
        hover_data=[
            "total_orders",
            "total_profit"
        ],
        color_continuous_scale="Blues",
        title="Global Revenue Distribution"
    )

    fig.update_geos(
        bgcolor="#111827",
        showframe=False
    )

    st.plotly_chart(
        format_chart(fig, height=500),
        use_container_width=True,
        key="global_map"
    )

    left, right = st.columns(2)

    with left:

        regional_summary = regions.groupby(
            "region",
            as_index=False
        )["total_revenue"].sum()

        fig = px.bar(
            regional_summary,
            x="region",
            y="total_revenue",
            color="region",
            title="Revenue by Region"
        )

        show_chart(
            fig,
            "global_regions"
        )

    with right:

        fig = px.pie(
            shipping,
            names="shipping_mode",
            values="total_orders",
            hole=0.55,
            title="Shipping Mode Distribution"
        )

        show_chart(
            fig,
            "global_shipping"
        )

    st.subheader("Regional Performance")

    st.dataframe(
        regions,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Shipping Performance")

    st.dataframe(
        shipping,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Regional Analytics",
        data=regions.to_csv(index=False),
        file_name="regional_analytics.csv",
        mime="text/csv",
        key="regional_download"
    )


# =====================================================
# PAGE 4: INVENTORY INTELLIGENCE
# =====================================================

def inventory_intelligence():

    st.header("Intelligent Inventory Monitoring")

    st.caption(
        "Live Stock Levels | Inventory Risk | "
        "Replenishment Planning"
    )

    inventory = load_data("""
        SELECT *
        FROM realtime.vw_inventory_monitor
        ORDER BY stock_quantity
    """)

    inventory_kpis = load_data("""
        SELECT *
        FROM realtime.vw_inventory_kpis
    """)

    alert_kpis = load_data("""
        SELECT *
        FROM realtime.vw_alert_kpis
    """)

    kpi = inventory_kpis.iloc[0]

    # INVENTORY KPI CARDS

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Products",
        int(kpi["total_products"])
    )

    c2.metric(
        "Available Stock",
        f"{int(kpi['total_stock']):,}"
    )

    c3.metric(
        "Healthy Products",
        int(kpi["healthy_products"])
    )

    c4.metric(
        "Low Stock Products",
        int(kpi["low_stock_products"])
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Critical Products",
        int(kpi["critical_products"])
    )

    c6.metric(
        "Out of Stock",
        int(kpi["out_of_stock_products"])
    )

    c7.metric(
        "Recommended Reorder",
        f"{int(kpi['total_recommended_reorder']):,} units"
    )

    c8.metric(
        "Active Alerts",
        int(
            alert_kpis.iloc[0]["total_active_alerts"]
        )
    )

    if inventory.empty:

        st.warning(
            "Inventory is empty. Execute "
            "inventory_seed.sql in Neon."
        )

        return

    st.divider()

    # STOCK RISK ANALYTICS

    st.subheader("Stock Level and Risk Analysis")

    left, right = st.columns(2)

    with left:

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=inventory["product_name"],
            y=inventory["stock_quantity"],
            name="Available Stock",
            marker_color="#38BDF8"
        ))

        fig.add_trace(go.Bar(
            x=inventory["product_name"],
            y=inventory["reorder_point"],
            name="Reorder Point",
            marker_color="#F59E0B"
        ))

        fig.add_trace(go.Bar(
            x=inventory["product_name"],
            y=inventory["safety_stock"],
            name="Safety Stock",
            marker_color="#EF4444"
        ))

        fig.update_layout(
            title="Inventory vs Stock Thresholds",
            barmode="group",
            yaxis_title="Units"
        )

        show_chart(
            fig,
            "inventory_thresholds"
        )

    with right:

        status_counts = (
            inventory["inventory_status"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="products")
        )

        fig = px.pie(
            status_counts,
            names="status",
            values="products",
            hole=0.60,
            color="status",
            title="Inventory Health Distribution",
            color_discrete_map={
                "Healthy": "#22C55E",
                "Low Stock": "#F59E0B",
                "Critical": "#F97316",
                "Out of Stock": "#EF4444"
            }
        )

        show_chart(
            fig,
            "inventory_health"
        )

    # STOCK UTILIZATION

    st.subheader("Product-Level Stock Availability")

    fig = px.bar(
        inventory.sort_values(
            "stock_quantity"
        ),
        x="stock_quantity",
        y="product_name",
        orientation="h",
        color="inventory_status",
        title="Available Inventory by Product",
        color_discrete_map={
            "Healthy": "#22C55E",
            "Low Stock": "#F59E0B",
            "Critical": "#F97316",
            "Out of Stock": "#EF4444"
        }
    )

    show_chart(
        fig,
        "inventory_availability"
    )

    # REPLENISHMENT RECOMMENDATIONS

    st.divider()

    st.subheader("Intelligent Replenishment Planning")

    reorder = inventory[
        inventory["recommended_reorder_quantity"] > 0
    ].copy()

    if reorder.empty:

        st.success(
            "All products are above their "
            "replenishment thresholds."
        )

    else:

        st.warning(
            f"{len(reorder)} products require "
            "replenishment."
        )

        fig = px.bar(
            reorder.sort_values(
                "recommended_reorder_quantity"
            ),
            x="recommended_reorder_quantity",
            y="product_name",
            orientation="h",
            color="inventory_status",
            title="Recommended Replenishment",
            color_discrete_map={
                "Low Stock": "#F59E0B",
                "Critical": "#F97316",
                "Out of Stock": "#EF4444"
            }
        )

        show_chart(
            fig,
            "inventory_replenishment"
        )

        st.dataframe(
            reorder[[
                "product_name",
                "stock_quantity",
                "reorder_point",
                "recommended_reorder_quantity",
                "lead_time_days",
                "inventory_status"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Replenishment Plan",
            data=reorder.to_csv(index=False),
            file_name="replenishment_plan.csv",
            mime="text/csv",
            key="replenishment_download"
        )

    st.caption(
        "Replenishment quantities are rule-based "
        "recommendations using synthetic stock thresholds."
    )

    # INVENTORY REGISTER

    st.subheader("Live Inventory Register")

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True,
        column_config={
            "stock_quantity":
                st.column_config.NumberColumn(
                    "Available Stock",
                    format="%d units"
                ),
            "recommended_reorder_quantity":
                st.column_config.NumberColumn(
                    "Recommended Reorder",
                    format="%d units"
                )
        }
    )

    st.download_button(
        "Download Inventory Report",
        data=inventory.to_csv(index=False),
        file_name="live_inventory_report.csv",
        mime="text/csv",
        key="inventory_download"
    )


# =====================================================
# PAGE 5: OPERATIONAL ALERT CENTER
# =====================================================

def operational_alerts():

    st.header("Operational Alert Center")

    st.caption(
        "Automated Database Alerts | "
        "Risk Prioritization | Inventory Monitoring"
    )

    alerts = load_data("""
        SELECT *
        FROM realtime.vw_active_alerts
        ORDER BY created_at DESC
    """)

    alert_kpis = load_data("""
        SELECT *
        FROM realtime.vw_alert_kpis
    """)

    kpi = alert_kpis.iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Active Alerts",
        int(kpi["total_active_alerts"])
    )

    c2.metric(
        "Critical",
        int(kpi["critical_alerts"])
    )

    c3.metric(
        "High Priority",
        int(kpi["high_alerts"])
    )

    c4.metric(
        "Medium Priority",
        int(kpi["medium_alerts"])
    )

    c5.metric(
        "Low Priority",
        int(kpi["low_alerts"])
    )

    st.divider()

    if alerts.empty:

        st.success(
            "No active business alerts."
        )

        return

    # ALERT SEVERITY DISTRIBUTION

    severity_counts = (
        alerts["severity"]
        .value_counts()
        .rename_axis("severity")
        .reset_index(name="alerts")
    )

    fig = px.pie(
        severity_counts,
        names="severity",
        values="alerts",
        hole=0.60,
        color="severity",
        title="Alert Severity Distribution",
        color_discrete_map={
            "Critical": "#DC2626",
            "High": "#F97316",
            "Medium": "#F59E0B",
            "Low": "#38BDF8"
        }
    )

    show_chart(
        fig,
        "alert_distribution"
    )

    # ALERT PRIORITIZATION

    priority = {
        "Critical": 0,
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    alerts["priority"] = (
        alerts["severity"]
        .map(priority)
        .fillna(4)
    )

    alerts = alerts.sort_values(
        ["priority", "created_at"],
        ascending=[True, False]
    )

    st.subheader("Priority Business Alerts")

    for _, row in alerts.head(15).iterrows():

        message = (
            f"{row['severity']} | "
            f"{row['alert_message']}"
        )

        if row["severity"] in [
            "Critical",
            "High"
        ]:

            st.error(message)

        elif row["severity"] == "Medium":

            st.warning(message)

        else:

            st.info(message)

    # COMPLETE ALERT REGISTER

    st.subheader("Active Alert Register")

    display_alerts = alerts.drop(
        columns=["priority"]
    )

    st.dataframe(
        display_alerts,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Business Alerts",
        data=display_alerts.to_csv(index=False),
        file_name="business_alerts.csv",
        mime="text/csv",
        key="alerts_download"
    )


# =====================================================
# PAGE 6: PIPELINE MONITORING
# =====================================================

def pipeline_monitoring():

    st.header("Real-Time Pipeline Monitoring")

    events = load_data("""
        SELECT *
        FROM realtime.vw_event_monitor
    """)

    trends = load_data("""
        SELECT *
        FROM realtime.vw_live_minute_trends
        ORDER BY time_bucket
    """)

    transactions = load_data("""
        SELECT *
        FROM realtime.vw_recent_transactions
        ORDER BY order_timestamp DESC
    """)

    event = events.iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Recorded Events",
        int(event["total_events"])
    )

    c2.metric(
        "Processed Events",
        int(event["processed_events"])
    )

    c3.metric(
        "Pending Events",
        int(event["pending_events"])
    )

    c4.metric(
        "Recorded Failed Events",
        int(event["failed_events"])
    )

    c5.metric(
        "Recorded Success Rate",
        f"{event['processing_success_rate']:.2f}%"
    )

    st.caption(
        "Rejected or rolled-back transactions may "
        "not appear in the database event monitor."
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=float(
                event["processing_success_rate"]
            ),
            number={
                "suffix": "%"
            },
            title={
                "text": "Recorded Processing Rate"
            },
            gauge={
                "axis": {
                    "range": [0, 100]
                },
                "bar": {
                    "color": "#22C55E"
                },
                "steps": [
                    {
                        "range": [0, 70],
                        "color": "#7F1D1D"
                    },
                    {
                        "range": [70, 90],
                        "color": "#92400E"
                    },
                    {
                        "range": [90, 100],
                        "color": "#14532D"
                    }
                ]
            }
        ))

        show_chart(
            fig,
            "pipeline_gauge"
        )

    with right:

        status_data = pd.DataFrame({
            "Status": [
                "Processed",
                "Pending",
                "Failed"
            ],
            "Events": [
                int(event["processed_events"]),
                int(event["pending_events"]),
                int(event["failed_events"])
            ]
        })

        fig = px.pie(
            status_data,
            names="Status",
            values="Events",
            hole=0.55,
            color="Status",
            title="Event Processing Distribution",
            color_discrete_map={
                "Processed": "#22C55E",
                "Pending": "#F59E0B",
                "Failed": "#EF4444"
            }
        )

        show_chart(
            fig,
            "pipeline_distribution"
        )

    if not trends.empty:

        fig = px.line(
            trends,
            x="time_bucket",
            y="total_orders",
            markers=True,
            title="Accepted Order Throughput per Minute",
            color_discrete_sequence=[
                "#38BDF8"
            ]
        )

        fig.update_layout(
            xaxis_title="Time",
            yaxis_title="Orders per Minute"
        )

        show_chart(
            fig,
            "pipeline_throughput"
        )

    st.subheader("Recent Transaction Activity")

    st.dataframe(
        transactions,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Transaction Activity",
        data=transactions.to_csv(index=False),
        file_name="transaction_activity.csv",
        mime="text/csv",
        key="pipeline_download"
    )


# =====================================================
# AUTOMATIC REFRESH AND PAGE ROUTING
# =====================================================
# ==========================================
# UNIFIED PIPELINE MONITORING
# ==========================================

def unified_pipeline_monitoring():

    st.header("Pipeline Monitoring Center")

    st.caption(
        "Real-Time Operations | Automation Health | "
        "Execution Analytics | Failure Monitoring"
    )

    tab1, tab2 = st.tabs([
        "📡 Live Pipeline Monitoring",
        "⚙️ Automation Monitoring"
    ])

    with tab1:

        try:

            pipeline_monitoring()

        except Exception as error:

            st.error(
                "Unable to load live pipeline monitoring."
            )

            st.caption(
                f"Error type: {type(error).__name__}"
            )

    with tab2:

        try:

            render_automation_monitoring()

        except Exception as error:

            st.error(
                "Unable to load automation monitoring."
            )

            st.caption(
                f"Error type: {type(error).__name__}"
            )
@st.fragment(
    run_every=refresh_interval if auto_refresh else None
)
def render_dashboard():
    if page == "Pipeline Monitoring":

        unified_pipeline_monitoring()

        return
        # ==========================================
    # SIMULATION AND FORECASTING DASHBOARDS
    # ==========================================

    simulation_pages = {

        "Demand Forecasting Intelligence":
            render_demand_intelligence,

        "Inventory Optimization Intelligence":
            render_inventory_optimization,

        "Procurement Intelligence":
            render_procurement_intelligence,

        "Forecast Model Performance":
            render_forecast_performance
    }

    if page in simulation_pages:

        try:

            simulation_pages[page]()

        except FileNotFoundError:

            st.error(
                "Required analytics reports are missing."
            )

            st.info(
                "Run the corresponding forecasting "
                "or optimization pipeline."
            )

        except Exception as error:

            st.error(
                f"Unable to load {page}."
            )

            st.exception(error)

        return

    try:

        # VERIFY CLOUD DATABASE CONNECTION

        load_data("SELECT 1 AS connection_status")

        st.success(
            "Neon Cloud PostgreSQL Connected"
        )

        st.caption(
            f"Last refreshed: {current_timestamp()}"
        )

    except Exception:

        logger.error(
            "Cloud database connection failed."
        )

        st.error(
            "Database connection failed. "
            "Check your Neon connection settings."
        )

        return

    try:

        if page == "Executive Overview":

            executive_overview()

        elif page == "Product Intelligence":

            product_intelligence()

        elif page == "Global Operations":

            global_operations()

        elif page == "Inventory Intelligence":

            inventory_intelligence()

        elif page == "Operational Alert Center":

            operational_alerts()

        elif page == "Predictive Shipment Intelligence":

            render_predictive_analytics()

    except Exception as error:

        logger.error(
            "Dashboard page failed: %s",
            type(error).__name__
        )

        st.error(
            f"Unable to load {page}. "
            "Verify the required SQL views and columns."
        )

        st.info(
            "Check that realtime_views.sql and "
            "inventory_automation.sql have been "
            "executed successfully in Neon."
        )


# =====================================================
# START DASHBOARD
# =====================================================

render_dashboard()


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Real-Time Supply Chain Intelligence System | "
    "Developed by Kattubadi Mohammed Wayiz | "
    "Version 2.0 | Synthetic Transaction Data"
)


# ==========================================
# APPLICATION FOOTER
# ==========================================

control_tower_footer()

