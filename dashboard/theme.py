"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Centralized Enterprise Dashboard Theme
"""

import streamlit as st


def apply_enterprise_theme():

    st.markdown(
        """
        <style>

        /* =====================================
           APPLICATION BACKGROUND
        ===================================== */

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

        /* =====================================
           MAIN CONTENT
        ===================================== */

        .block-container {
            padding-top: 3.5rem;
            padding-bottom: 3rem;
            padding-left: 2.5rem;
            padding-right: 2.5rem;
            max-width: 1800px;
        }

        /* =====================================
           HEADINGS
        ===================================== */

        h1 {
            color: #F8FAFC !important;
            font-weight: 750 !important;
            letter-spacing: -0.8px;
        }

        h2 {
            color: #F1F5F9 !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        h3 {
            color: #E2E8F0 !important;
            font-weight: 650 !important;
        }

        /* =====================================
           SIDEBAR
        ===================================== */

        [data-testid="stSidebar"] {
            background-color: #0D1729;
            border-right: 1px solid #243247;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #F8FAFC !important;
        }

        [data-testid="stSidebar"] p {
            color: #CBD5E1;
        }

        [data-testid="stSidebar"]
        [role="radiogroup"] {
            gap: 6px;
        }

        [data-testid="stSidebar"]
        [role="radiogroup"] label {
            padding: 10px 12px;
            border-radius: 9px;
            transition: background-color 0.2s ease;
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

        /* =====================================
           KPI CARDS
        ===================================== */

        [data-testid="stMetric"] {

            background: linear-gradient(
                135deg,
                #142238,
                #101B2D
            );

            border: 1px solid #263B55;

            border-top: 3px solid #38BDF8;

            border-radius: 15px;

            padding: 18px 20px;

            min-height: 125px;

            box-shadow:
                0 5px 16px rgba(0, 0, 0, 0.18);

            transition:
                border-color 0.2s ease,
                transform 0.2s ease;
        }

        [data-testid="stMetric"]:hover {

            border-color: #38BDF8;

            transform: translateY(-3px);

            box-shadow:
                0 8px 24px rgba(56, 189, 248, 0.12);
        }

        [data-testid="stMetricLabel"] p {

            color: #A9BBD3 !important;

            font-size: 14px !important;

            font-weight: 500 !important;
        }

        [data-testid="stMetricValue"] {

            color: #F8FAFC !important;

            font-size: clamp(
                1.45rem,
                2.1vw,
                2.3rem
            ) !important;

            font-weight: 700 !important;
        }

        [data-testid="stMetricDelta"] {

            font-size: 13px !important;
        }

        /* =====================================
           CHART CONTAINERS
        ===================================== */

        [data-testid="stPlotlyChart"] {

            background-color: #111827;

            border: 1px solid #26354A;

            border-radius: 15px;

            padding: 8px;

            overflow: hidden;

            box-shadow:
                0 4px 14px rgba(0, 0, 0, 0.15);
        }

        /* =====================================
           FILTERS
        ===================================== */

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

        /* =====================================
           BUTTONS
        ===================================== */

        .stButton > button,
        .stDownloadButton > button {

            background-color: #1D4ED8;

            color: #FFFFFF;

            border: 1px solid #2563EB;

            border-radius: 9px;

            padding: 10px 18px;

            font-weight: 600;

            transition: background-color 0.2s ease;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {

            background-color: #2563EB;

            border-color: #60A5FA;

            color: #FFFFFF;
        }

        .stButton > button:disabled,
        .stDownloadButton > button:disabled {

            background-color: #334155;

            color: #94A3B8;

            border-color: #475569;
        }

        /* =====================================
           DATA TABLES
        ===================================== */

        [data-testid="stDataFrame"] {

            border: 1px solid #26354A;

            border-radius: 12px;

            overflow: hidden;
        }

        /* =====================================
           ALERTS
        ===================================== */

        [data-testid="stAlert"] {

            border-radius: 12px;

            overflow: hidden;
        }

        /* =====================================
           TABS
        ===================================== */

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

        /* =====================================
           EXPANDERS
        ===================================== */

        [data-testid="stExpander"] {

            background-color: #101B2D;

            border: 1px solid #26354A;

            border-radius: 12px;
        }

        /* =====================================
           DIVIDERS
        ===================================== */

        hr {

            border-color: #243247 !important;

            margin-top: 1.5rem !important;

            margin-bottom: 1.5rem !important;
        }

        /* =====================================
           CUSTOM BRANDING
        ===================================== */

        .control-brand {

            background: linear-gradient(
                135deg,
                #0F2A46,
                #153A5F
            );

            border: 1px solid #245078;

            border-radius: 14px;

            padding: 20px;

            margin-bottom: 22px;
        }

        .control-brand-title {

            color: #FFFFFF;

            font-size: 20px;

            font-weight: 750;

            letter-spacing: 0.5px;
        }

        .control-brand-subtitle {

            color: #93C5FD;

            font-size: 12px;

            margin-top: 7px;

            letter-spacing: 1.4px;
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

            font-size: 24px;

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

        /* =====================================
           MOBILE RESPONSIVENESS
        ===================================== */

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
        """,
        unsafe_allow_html=True
    )


# ==========================================
# SIDEBAR BRANDING
# ==========================================

def render_sidebar_brand():

    st.markdown(
        """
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
        """,
        unsafe_allow_html=True
    )


# ==========================================
# MAIN APPLICATION BANNER
# ==========================================

def render_system_banner():

    st.markdown(
        """
        <div class="system-banner">

            <div>

                <div class="system-title">
                    Supply Chain Intelligence Platform
                </div>

                <div class="system-subtitle">
                    Operations · Forecasting · Inventory
                    · Procurement · Automation
                </div>

            </div>

            <div class="system-badge">
                ANALYTICS V2.0
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# APPLICATION FOOTER
# ==========================================

def render_footer():

    st.divider()

    st.caption(
        "Supply Chain Intelligence Platform v2.0 | "
        "Python • PostgreSQL • Machine Learning • Streamlit"
    )