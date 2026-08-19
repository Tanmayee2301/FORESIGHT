import os
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

# ============================================================
# FORESIGHT
# Dark Vuesy-style Retail Demand & Inventory Dashboard
# Uses ONLY the existing project CSV outputs.
# ============================================================

st.set_page_config(
    page_title="FORESIGHT",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PATHS
# ============================================================

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
OUTPUTS = ROOT / "outputs"

FILES = {
    "master": OUTPUTS / "foresight_master_data.csv",
    "risk": OUTPUTS / "risk_scores.csv",
    "recommendations": OUTPUTS / "recommendations.csv",
    "future": OUTPUTS / "future_demand_forecast.csv",
    "forecast": OUTPUTS / "forecast_results.csv",
    "model": OUTPUTS / "model_metrics.csv",
    "baseline": OUTPUTS / "baseline_metrics.csv",
    "backtest": OUTPUTS / "baseline_backtest_results.csv",
}


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def read_csv(path):
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


master = read_csv(FILES["master"])
risk = read_csv(FILES["risk"])
recommendations = read_csv(FILES["recommendations"])
future = read_csv(FILES["future"])
forecast = read_csv(FILES["forecast"])
model_metrics = read_csv(FILES["model"])
baseline_metrics = read_csv(FILES["baseline"])
backtest = read_csv(FILES["backtest"])


# ============================================================
# SAFE HELPERS
# ============================================================

def safe_sum(df, col):
    if col not in df.columns:
        return 0.0
    return pd.to_numeric(df[col], errors="coerce").fillna(0).sum()


def safe_mean(df, col):
    if col not in df.columns or len(df) == 0:
        return 0.0
    return pd.to_numeric(df[col], errors="coerce").fillna(0).mean()


def safe_max(df, col):
    if col not in df.columns or len(df) == 0:
        return 0.0
    return pd.to_numeric(df[col], errors="coerce").fillna(0).max()


def money(value):
    return f"₹{float(value):,.0f}"


def compact(value):
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{value/1_000:.1f}K"
    return f"{value:,.0f}"


def first_existing(df, names, default=0.0):
    for name in names:
        if name in df.columns:
            return df[name]
    return pd.Series(default, index=df.index)


# Make sure future forecast dates are usable.
if not future.empty and "Date" in future.columns:
    future["Date"] = pd.to_datetime(future["Date"], errors="coerce")


# ============================================================
# DARK VUESY-STYLE CSS
# ============================================================

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #202034;
    color: #f4f3fb;
}

header[data-testid="stHeader"] {
    background: #202034 !important;
    border-bottom: 1px solid rgba(255,255,255,.06);
    height: 0 !important;
    min-height: 0 !important;
}

[data-testid="stHeader"] > div {
    display: none !important;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

[data-testid="stAppViewContainer"] {
    background: #202034 !important;
}

[data-testid="stAppViewContainer"] > .main {
    background: #202034 !important;
}

[data-testid="stVerticalBlock"] {
    max-width: 100%;
}

div[data-testid="stMarkdownContainer"] {
    overflow: visible !important;
}

.topbar {
    position: relative !important;
    top: 0 !important;
    z-index: 1 !important;
}

.block-container {
    padding: 0.35rem 1.35rem 2rem 1.35rem !important;
    max-width: 100% !important;
    width: 100% !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #1b1b2c !important;
    border-right: 1px solid rgba(255,255,255,.06);
}

section[data-testid="stSidebar"] > div {
    padding: 0.7rem 0.85rem;
}

section[data-testid="stSidebar"] {
    top: 0 !important;
}

.sidebar-brand {
    padding: 9px 7px 20px 7px;
    border-bottom: 1px solid rgba(255,255,255,.07);
    margin-bottom: 16px;
}

.sidebar-brand-row {
    display: flex;
    align-items: center;
    gap: 10px;
}

.logo-box {
    width: 29px;
    height: 29px;
    border-radius: 8px;
    background: #7865dc;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 14px;
    font-weight: 700;
}

.brand-name {
    color: #f8f7ff;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: .3px;
}

.brand-sub {
    color: #74748b;
    font-size: 9px;
    margin-top: 8px;
    letter-spacing: .7px;
}

.sidebar-section {
    color: #6e6e85;
    text-transform: uppercase;
    letter-spacing: 1.1px;
    font-size: 9px;
    margin: 18px 5px 8px 5px;
}

.sidebar-profile {
    background: #24243a;
    border: 1px solid rgba(255,255,255,.06);
    border-radius: 9px;
    padding: 14px 10px;
    text-align: center;
    margin-bottom: 15px;
}

.profile-avatar {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    margin: 0 auto 8px auto;
    background: linear-gradient(135deg,#7d6ae5,#4e467f);
    border: 3px solid rgba(255,255,255,.12);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 20px;
}

.profile-name {
    color: #f0eff8;
    font-size: 13px;
    font-weight: 600;
}

.profile-role {
    color: #77778f;
    font-size: 9px;
    margin-top: 5px;
}

div[data-testid="stRadio"] > label {
    display: none;
}

div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 3px;
}

div[data-testid="stRadio"] label {
    border: 1px solid transparent;
    background: transparent;
    border-radius: 7px;
    padding: 8px 8px;
    color: #9696ad !important;
    font-size: 11px;
}

div[data-testid="stRadio"] label:hover {
    background: rgba(123,97,255,.09);
    color: #fff !important;
}

div[data-testid="stRadio"] label[data-checked="true"] {
    background: #7460d6;
    color: white !important;
    border-color: #8775e7;
    box-shadow: 0 5px 16px rgba(91,73,178,.25);
}

.sidebar-footer {
    color: #606078;
    font-size: 9px;
    line-height: 1.7;
    padding: 12px 6px;
    border-top: 1px solid rgba(255,255,255,.06);
    margin-top: 15px;
}

/* TOP BAR */

.topbar {
    height: 54px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(255,255,255,.06);
    margin-bottom: 20px;
}

.top-search {
    background: #2a2a42;
    border: 1px solid rgba(255,255,255,.06);
    border-radius: 6px;
    color: #77778d;
    font-size: 11px;
    padding: 9px 15px;
    width: 200px;
}

.top-right {
    display: flex;
    align-items: center;
    gap: 16px;
    color: #8b8ba0;
    font-size: 11px;
}

.top-avatar {
    width: 29px;
    height: 29px;
    border-radius: 50%;
    background: linear-gradient(135deg,#7e70cf,#484463);
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: 700;
    font-size: 10px;
}

/* TITLES */

.page-title {
    color: #f5f4fb;
    font-size: 25px;
    font-weight: 700;
    margin-bottom: 3px;
}

.page-subtitle {
    color: #7f7f97;
    font-size: 10px;
    margin-bottom: 17px;
}

.section-title {
    color: #e9e8f2;
    font-size: 13px;
    font-weight: 600;
    margin: 0 0 10px 0;
}

/* METRIC CARDS */

.metric-card {
    background: #2b2b43;
    border: 1px solid rgba(255,255,255,.055);
    border-radius: 6px;
    padding: 14px 14px 13px 14px;
    min-height: 91px;
    box-shadow: 0 8px 20px rgba(0,0,0,.12);
}

.metric-label {
    color: #85859b;
    font-size: 9px;
    text-transform: uppercase;
    letter-spacing: .65px;
}

.metric-value {
    color: #f8f7fc;
    font-size: 20px;
    font-weight: 700;
    margin-top: 9px;
}

.metric-note {
    color: #707089;
    font-size: 8px;
    margin-top: 3px;
}

.metric-icon {
    float: right;
    width: 25px;
    height: 25px;
    border-radius: 7px;
    background: #3b3858;
    color: #a597f5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
}

/* PANELS */

.panel {
    background: #29293f;
    border: 1px solid rgba(255,255,255,.055);
    border-radius: 6px;
    padding: 15px;
    box-shadow: 0 8px 22px rgba(0,0,0,.12);
}

.big-panel {
    background: #29293f;
    border: 1px solid rgba(255,255,255,.055);
    border-radius: 6px;
    padding: 18px;
    min-height: 350px;
}

.panel-title {
    color: #f1f0f7;
    font-size: 13px;
    font-weight: 600;
}

.panel-sub {
    color: #77778e;
    font-size: 9px;
    margin-top: 4px;
}

/* ALERT */

.alert {
    background: rgba(225,103,110,.09);
    border: 1px solid rgba(225,103,110,.25);
    border-radius: 6px;
    padding: 11px 14px;
    color: #d5d2df;
    font-size: 10px;
    margin-bottom: 15px;
}

.alert b {
    color: #f07b82;
}

/* TABLE */

.dataframe {
    background: #29293f !important;
}

/* SELECTS */

div[data-testid="stSelectbox"] label {
    color: #77778f !important;
    font-size: 9px !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #24243a !important;
    border-color: rgba(255,255,255,.07) !important;
    color: #dddce8 !important;
}

/* BUTTON */

.stButton > button {
    background: #7360d7;
    color: white;
    border: 0;
    border-radius: 5px;
    font-size: 10px;
}


/* FINAL LAYOUT FIX */
[data-testid="stHorizontalBlock"] {
    width: 100% !important;
    max-width: 100% !important;
    overflow: visible !important;
}

[data-testid="column"] {
    min-width: 0 !important;
}

.element-container {
    width: 100% !important;
}

.stPlotlyChart {
    width: 100% !important;
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-row">
                <div class="logo-box">◆</div>
                <div class="brand-name">FORESIGHT</div>
            </div>
            <div class="brand-sub">DEMAND & INVENTORY INTELLIGENCE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-profile">
            <div class="profile-avatar">N</div>
            <div class="profile-name">NorthBay Living⌄</div>
            <div class="profile-role">Operations Dashboard</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-section">Navigation</div>', unsafe_allow_html=True)

    pages = [
        "Dashboard",
        "Sales Analytics",
        "Demand Forecast",
        "Product Intelligence",
        "Store Analytics",
        "Inventory Management",
        "Stockout Risk",
        "Overstock & Markdown",
        "AI Recommendations",
        "Model Intelligence",
    ]

    icons = ["⌂", "▥", "▱", "▣", "▤", "□", "⚠", "↘", "✦", "◉"]

    if "page" not in st.session_state:
        st.session_state.page = "Dashboard"

    selected = st.radio(
        "Navigation",
        pages,
        index=pages.index(st.session_state.page),
        format_func=lambda p: f"{icons[pages.index(p)]}  {p}",
        label_visibility="collapsed",
    )

    st.session_state.page = selected

    st.markdown('<div class="sidebar-section">System</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="sidebar-footer">
            FORESIGHT ANALYTICS PLATFORM<br>
            XGBoost Demand Forecast Engine<br>
            Inventory Risk & Replenishment<br>
            <span style="color:#45455c">v1.0 • Local project data</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# COMMON DASHBOARD VALUES
# ============================================================

total_stores = risk["Store ID"].nunique() if "Store ID" in risk.columns else 0
total_products = risk["Product ID"].nunique() if "Product ID" in risk.columns else 0
total_inventory = safe_sum(risk, "Current_Inventory")
total_forecast = safe_sum(risk, "Total_Forecast_Demand")
avg_daily = safe_mean(risk, "Average_Daily_Demand")
units_at_risk = safe_sum(risk, "Units_At_Risk")
sales_at_risk = safe_sum(risk, "Sales_At_Risk")
value_at_stake = safe_sum(risk, "Rupee_Value_At_Stake")

high_risk_count = 0
if "Overall_Risk" in risk.columns:
    high_risk_count = (
        risk["Overall_Risk"].astype(str).str.lower().eq("high").sum()
    )

avg_coverage = safe_mean(risk, "Inventory_Coverage_Days")


# ============================================================
# DASHBOARD
# ============================================================

if st.session_state.page == "Dashboard":

    st.markdown(
        '<div class="page-title">Vertical</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">FORESIGHT demand planning and inventory command center</div>',
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # KPI ROW — like target Vuesy screenshot
    # --------------------------------------------------------

    cols = st.columns(6)

    cards = [
        ("⌁", "PRODUCTS", compact(total_products), "20 SKUs analysed"),
        ("↗", "30-DAY FORECAST", compact(total_forecast), "Expected demand units"),
        ("▦", "CURRENT INVENTORY", compact(total_inventory), "Units available"),
        ("★", "HIGH-RISK SKUs", compact(high_risk_count), "Immediate attention"),
        ("₹", "SALES AT RISK", money(sales_at_risk), "Potential exposure"),
        ("◆", "VALUE AT STAKE", money(value_at_stake), "Business impact"),
    ]

    for col, card in zip(cols, cards):
        with col:
            icon, label, value, note = card
            st.markdown(
                f"""
                <div class="metric-card">
                    <span class="metric-icon">{icon}</span>
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # MAIN 3-PANEL ROW
    # --------------------------------------------------------

    left, middle, right = st.columns([1.05, 2.15, 1.15])

    # TOTAL FORECAST CARD
    with left:

        st.markdown(
            """
            <div class="big-panel">
                <div class="panel-title">Total Forecast Demand</div>
                <div class="panel-sub">30-day projected demand across all stores</div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div style="font-size:30px;font-weight:700;color:#faf9ff;margin-top:20px;">
                {total_forecast:,.0f}
            </div>
            <div style="font-size:9px;color:#73738b;margin-top:4px;">
                Forecast units
            </div>
            """,
            unsafe_allow_html=True,
        )

        # small sparkline based on future forecast
        if not future.empty and "Date" in future.columns and "Predicted_Demand" in future.columns:

            daily = (
                future.groupby("Date", as_index=False)["Predicted_Demand"]
                .sum()
                .sort_values("Date")
            )

            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=daily["Date"],
                    y=daily["Predicted_Demand"],
                    mode="lines",
                    line=dict(color="#6fd1b0", width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(111,209,176,.08)",
                    hovertemplate="%{x|%d %b}<br>%{y:,.0f} units<extra></extra>",
                )
            )

            fig.update_layout(
                height=110,
                margin=dict(l=0,r=0,t=10,b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                showlegend=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        st.markdown(
            f"""
            <div style="display:flex;gap:30px;margin-top:6px;">
                <div>
                    <div style="font-size:17px;font-weight:600;color:#63cbaa;">
                        {avg_daily:,.1f}
                    </div>
                    <div style="font-size:8px;color:#77778e;">Daily average</div>
                </div>
                <div>
                    <div style="font-size:17px;font-weight:600;color:#c9c4ef;">
                        {avg_coverage:.1f}
                    </div>
                    <div style="font-size:8px;color:#77778e;">Coverage days</div>
                </div>
            </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # STORE BAR CHART
    with middle:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Demand & Inventory by Store</div>
                <div class="panel-sub">Forecast demand compared with current inventory</div>
            """,
            unsafe_allow_html=True,
        )

        if not risk.empty and "Store ID" in risk.columns:

            store_df = (
                risk.groupby("Store ID", as_index=False)
                .agg(
                    Forecast=("Total_Forecast_Demand", "sum"),
                    Inventory=("Current_Inventory", "sum"),
                )
                .sort_values("Forecast", ascending=False)
            )

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    x=store_df["Store ID"],
                    y=store_df["Forecast"],
                    name="Forecast",
                    marker_color="#7561d6",
                    opacity=.95,
                )
            )

            fig.add_trace(
                go.Bar(
                    x=store_df["Store ID"],
                    y=store_df["Inventory"],
                    name="Inventory",
                    marker_color="#3f3d61",
                    opacity=.95,
                )
            )

            fig.update_layout(barmode="group")

            fig.update_xaxes(
                gridcolor="rgba(0,0,0,0)",
                color="#77778e",
            )

            fig.update_yaxes(
                gridcolor="rgba(255,255,255,.055)",
                color="#77778e",
                title="Units",
            )

            fig.update_layout(
                height=290,
                margin=dict(l=0,r=0,t=12,b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#a3a2b6", size=9),
                legend=dict(
                    orientation="h",
                    y=1.08,
                    x=1,
                    xanchor="right",
                    font=dict(size=9),
                ),
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        st.markdown("</div>", unsafe_allow_html=True)

    # RISK DONUT
    with right:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Inventory Risk</div>
                <div class="panel-sub">Current risk distribution</div>
            """,
            unsafe_allow_html=True,
        )

        if not risk.empty and "Overall_Risk" in risk.columns:

            counts = risk["Overall_Risk"].astype(str).value_counts()

            labels = counts.index.tolist()
            values = counts.values.tolist()

            color_map = {
                "High": "#e56d70",
                "Medium": "#e8a45d",
                "Low": "#61c9a7",
            }

            colors = [
                color_map.get(str(x).title(), "#7965dc")
                for x in labels
            ]

            fig = go.Figure(
                go.Pie(
                    labels=labels,
                    values=values,
                    hole=.70,
                    marker=dict(
                        colors=colors,
                        line=dict(color="#29293f", width=4),
                    ),
                    textinfo="percent",
                    textfont=dict(size=10, color="#f5f4fb"),
                    hovertemplate="%{label}<br>%{value} SKUs<extra></extra>",
                )
            )

            fig.update_layout(
                height=285,
                margin=dict(l=0,r=0,t=0,b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=True,
                legend=dict(
                    orientation="v",
                    y=.5,
                    x=1,
                    xanchor="right",
                    font=dict(size=8, color="#a8a7b8"),
                ),
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # ALERT
    # --------------------------------------------------------

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="alert">
            <b>● &nbsp; Inventory attention required</b><br>
            <span style="color:#9291a5;">
                {high_risk_count} SKUs currently have High risk.
                Average inventory coverage is {avg_coverage:.1f} days based on forecast demand.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # LOWER ROW
    # --------------------------------------------------------

    a, b, c = st.columns([1.1, 1.35, 1.15])

    # SALES AT RISK
    with a:
        st.markdown("<div class=\"panel-title\">Business Impact</div>", unsafe_allow_html=True)
        st.markdown("<div class=\"panel-sub\">Financial exposure identified by risk engine</div>", unsafe_allow_html=True)
        st.metric("Sales at risk", money(sales_at_risk))
        x, y = st.columns(2)
        with x:
            st.metric("Value at stake", money(value_at_stake))
        with y:
            st.metric("Units at risk", compact(units_at_risk))

    # PRIORITY REPLENISHMENT
    with b:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Priority Replenishment</div>
                <div class="panel-sub">Highest-value inventory actions</div>
            """,
            unsafe_allow_html=True,
        )

        if not risk.empty:

            sort_col = (
                "Rupee_Value_At_Stake"
                if "Rupee_Value_At_Stake" in risk.columns
                else "Sales_At_Risk"
            )

            priority = risk.sort_values(
                sort_col,
                ascending=False,
            ).head(6)

            for _, row in priority.iterrows():

                st.markdown(
                    f"""
                    <div style="
                        display:flex;
                        justify-content:space-between;
                        align-items:center;
                        padding:8px 0;
                        border-bottom:1px solid rgba(255,255,255,.045);
                    ">
                        <div>
                            <div style="color:#e6e5ef;font-size:10px;font-weight:600;">
                                {row.get('Store ID','-')} · {row.get('Product ID','-')}
                            </div>
                            <div style="color:#6f6f86;font-size:8px;margin-top:3px;">
                                Inventory {float(row.get('Current_Inventory',0)):,.0f}
                                · Coverage {float(row.get('Inventory_Coverage_Days',0)):.1f} days
                            </div>
                        </div>
                        <div style="text-align:right;">
                            <div style="color:#e9787d;font-size:10px;font-weight:600;">
                                {money(row.get(sort_col,0))}
                            </div>
                            <div style="color:#707088;font-size:8px;">
                                REORDER NOW
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("</div>", unsafe_allow_html=True)

    # TOP PRODUCTS
    with c:

        st.markdown(
            """
            <div class="panel">
                <div class="panel-title">Top Products</div>
                <div class="panel-sub">Highest forecast demand</div>
            """,
            unsafe_allow_html=True,
        )

        if not risk.empty and "Product ID" in risk.columns:

            top_products = (
                risk.groupby("Product ID", as_index=False)
                .agg(
                    Demand=("Total_Forecast_Demand", "sum"),
                    Inventory=("Current_Inventory", "sum"),
                )
                .sort_values("Demand", ascending=False)
                .head(7)
            )

            max_value = max(top_products["Demand"].max(), 1)

            for _, row in top_products.iterrows():

                width = int(
                    max(
                        5,
                        min(
                            100,
                            (row["Demand"] / max_value) * 100
                        )
                    )
                )

                st.markdown(
                    f"""
                    <div style="margin:10px 0;">
                        <div style="
                            display:flex;
                            justify-content:space-between;
                            font-size:9px;
                            color:#aaa9b9;
                        ">
                            <span>{row['Product ID']}</span>
                            <span>{row['Demand']:,.0f}</span>
                        </div>
                        <div style="
                            background:#202035;
                            height:5px;
                            border-radius:10px;
                            margin-top:5px;
                        ">
                            <div style="
                                width:{width}%;
                                height:5px;
                                border-radius:10px;
                                background:#7965dc;
                            "></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("</div>", unsafe_allow_html=True)


# ============================================================
# DEMAND FORECAST
# ============================================================

elif st.session_state.page == "Demand Forecast":

    st.markdown(
        '<div class="page-title">Demand Forecast</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">30-day projected demand from the completed FORESIGHT forecasting model</div>',
        unsafe_allow_html=True,
    )

    if future.empty:

        st.error(
            "future_demand_forecast.csv was not found in the outputs folder."
        )

    else:

        f1, f2 = st.columns(2)

        store_options = (
            ["All Stores"]
            + sorted(future["Store ID"].astype(str).unique().tolist())
            if "Store ID" in future.columns
            else ["All Stores"]
        )

        product_options = (
            ["All Products"]
            + sorted(future["Product ID"].astype(str).unique().tolist())
            if "Product ID" in future.columns
            else ["All Products"]
        )

        with f1:
            chosen_store = st.selectbox("Store", store_options)

        with f2:
            chosen_product = st.selectbox("Product", product_options)

        df = future.copy()

        if chosen_store != "All Stores" and "Store ID" in df.columns:
            df = df[df["Store ID"].astype(str) == chosen_store]

        if chosen_product != "All Products" and "Product ID" in df.columns:
            df = df[df["Product ID"].astype(str) == chosen_product]

        if "Date" in df.columns and "Predicted_Demand" in df.columns:

            daily = (
                df.groupby("Date", as_index=False)["Predicted_Demand"]
                .sum()
                .sort_values("Date")
            )

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=daily["Date"],
                    y=daily["Predicted_Demand"],
                    mode="lines+markers",
                    line=dict(color="#7a65dd", width=3),
                    marker=dict(size=5, color="#8d7be5"),
                    name="Predicted Demand",
                )
            )

            fig.update_layout(
                height=480,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="#29293f",
                margin=dict(l=20,r=20,t=25,b=25),
                font=dict(color="#a8a7b9", size=10),
                xaxis=dict(
                    title="Date",
                    gridcolor="rgba(255,255,255,.055)",
                    color="#88879b",
                ),
                yaxis=dict(
                    title="Predicted Demand",
                    gridcolor="rgba(255,255,255,.055)",
                    color="#88879b",
                ),
                showlegend=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        k1, k2, k3 = st.columns(3)

        with k1:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">FORECAST RECORDS</div>
                    <div class="metric-value">{len(df):,}</div>
                    <div class="metric-note">Projected observations</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with k2:
            days = df["Date"].nunique() if "Date" in df.columns else 30
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">FORECAST HORIZON</div>
                    <div class="metric-value">{days}</div>
                    <div class="metric-note">Days</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with k3:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">PROJECTED DEMAND</div>
                    <div class="metric-value">{compact(safe_sum(df,'Predicted_Demand'))}</div>
                    <div class="metric-note">Forecast units</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# SALES ANALYTICS
# ============================================================

elif st.session_state.page == "Sales Analytics":

    st.markdown(
        '<div class="page-title">Sales Analytics</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Historical actual demand versus model-predicted demand</div>',
        unsafe_allow_html=True,
    )

    if forecast.empty:

        st.warning("forecast_results.csv was not found.")

    elif "Actual_Demand" in forecast.columns and "Predicted_Demand" in forecast.columns:

        actual = pd.to_numeric(
            forecast["Actual_Demand"],
            errors="coerce",
        )

        predicted = pd.to_numeric(
            forecast["Predicted_Demand"],
            errors="coerce",
        )

        c1, c2, c3, c4 = st.columns(4)

        mae = np.mean(np.abs(actual - predicted))
        rmse = np.sqrt(np.mean((actual - predicted) ** 2))
        corr = actual.corr(predicted)
        wape = (
            np.sum(np.abs(actual - predicted))
            / max(np.sum(np.abs(actual)), 1)
            * 100
        )

        vals = [
            ("MAE", mae, "Average error"),
            ("RMSE", rmse, "Error magnitude"),
            ("CORRELATION", corr, "Actual vs predicted"),
            ("WAPE", wape, "Aggregate forecast error"),
        ]

        for col, (label, value, note) in zip([c1,c2,c3,c4], vals):
            with col:
                display_value = (
                    f"{value:.3f}"
                    if label == "CORRELATION"
                    else f"{value:.2f}%"
                    if label == "WAPE"
                    else f"{value:.2f}"
                )

                st.markdown(
                    f"""
                    <div class="metric-card">
                        <div class="metric-label">{label}</div>
                        <div class="metric-value">{display_value}</div>
                        <div class="metric-note">{note}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<br>", unsafe_allow_html=True)

        sample = pd.DataFrame(
            {
                "Actual": actual,
                "Predicted": predicted,
            }
        ).dropna()

        sample = sample.sort_index().head(1000)

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=np.arange(len(sample)),
                y=sample["Actual"],
                mode="lines",
                name="Actual",
                line=dict(color="#6fc9a8", width=2),
            )
        )

        fig.add_trace(
            go.Scatter(
                x=np.arange(len(sample)),
                y=sample["Predicted"],
                mode="lines",
                name="Predicted",
                line=dict(color="#7965dc", width=2),
            )
        )

        fig.update_layout(
            height=430,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#29293f",
            margin=dict(l=20,r=20,t=20,b=20),
            font=dict(color="#9998ab", size=10),
            xaxis=dict(
                title="Validation Record",
                gridcolor="rgba(255,255,255,.05)",
            ),
            yaxis=dict(
                title="Demand",
                gridcolor="rgba(255,255,255,.05)",
            ),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )


# ============================================================
# PRODUCT INTELLIGENCE
# ============================================================

elif st.session_state.page == "Product Intelligence":

    st.markdown(
        '<div class="page-title">Product Intelligence</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Product-level forecast, inventory and financial exposure</div>',
        unsafe_allow_html=True,
    )

    if not risk.empty and "Product ID" in risk.columns:

        product_list = sorted(
            risk["Product ID"].astype(str).unique()
        )

        selected_product = st.selectbox(
            "Product",
            product_list,
        )

        df = risk[
            risk["Product ID"].astype(str)
            == selected_product
        ]

        k1, k2, k3, k4 = st.columns(4)

        metrics = [
            ("FORECAST DEMAND", safe_sum(df,"Total_Forecast_Demand"), "30-day"),
            ("INVENTORY", safe_sum(df,"Current_Inventory"), "Units"),
            ("UNITS AT RISK", safe_sum(df,"Units_At_Risk"), "Potential stockout"),
            ("VALUE AT STAKE", safe_sum(df,"Rupee_Value_At_Stake"), "Business impact"),
        ]

        for col, (label, value, note) in zip([k1,k2,k3,k4], metrics):
            with col:
                value_display = (
                    money(value)
                    if "VALUE" in label
                    else compact(value)
                )

                st.markdown(
                    f"""
                    <div class="metric-card">
                        <div class="metric-label">{label}</div>
                        <div class="metric-value">{value_display}</div>
                        <div class="metric-note">{note}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<br>", unsafe_allow_html=True)

        if "Store ID" in df.columns:

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    x=df["Store ID"],
                    y=df["Total_Forecast_Demand"],
                    name="Forecast Demand",
                    marker_color="#7865dc",
                )
            )

            fig.add_trace(
                go.Bar(
                    x=df["Store ID"],
                    y=df["Current_Inventory"],
                    name="Inventory",
                    marker_color="#3f3d61",
                )
            )

            fig.update_layout(
                barmode="group",
                height=410,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="#29293f",
                font=dict(color="#9998ab", size=10),
                margin=dict(l=20,r=20,t=20,b=20),
                xaxis=dict(gridcolor="rgba(255,255,255,0)"),
                yaxis=dict(gridcolor="rgba(255,255,255,.05)"),
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ============================================================
# STORE ANALYTICS
# ============================================================

elif st.session_state.page == "Store Analytics":

    st.markdown(
        '<div class="page-title">Store Analytics</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Compare forecast demand, inventory and risk by store</div>',
        unsafe_allow_html=True,
    )

    if not risk.empty:

        store_df = (
            risk.groupby("Store ID", as_index=False)
            .agg(
                Forecast_Demand=("Total_Forecast_Demand","sum"),
                Inventory=("Current_Inventory","sum"),
                Sales_At_Risk=("Sales_At_Risk","sum"),
            )
        )

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=store_df["Store ID"],
                y=store_df["Forecast_Demand"],
                name="Forecast",
                marker_color="#7865dc",
            )
        )

        fig.add_trace(
            go.Bar(
                x=store_df["Store ID"],
                y=store_df["Inventory"],
                name="Inventory",
                marker_color="#3f3d61",
            )
        )

        fig.update_layout(
            barmode="group",
            height=430,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#29293f",
            font=dict(color="#9998ab", size=10),
            margin=dict(l=20,r=20,t=20,b=20),
            xaxis=dict(gridcolor="rgba(255,255,255,0)"),
            yaxis=dict(gridcolor="rgba(255,255,255,.05)"),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )

        st.dataframe(
            store_df,
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# INVENTORY MANAGEMENT
# ============================================================

elif st.session_state.page == "Inventory Management":

    st.markdown(
        '<div class="page-title">Inventory Management</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Current inventory position and replenishment requirements</div>',
        unsafe_allow_html=True,
    )

    if not risk.empty:

        k1, k2, k3, k4 = st.columns(4)

        inventory_cards = [
            ("CURRENT INVENTORY", total_inventory, "Units"),
            ("FORECAST DEMAND", total_forecast, "30-day units"),
            ("UNITS AT RISK", units_at_risk, "Potential stockout"),
            ("SAFETY STOCK", safe_sum(risk,"Safety_Stock"), "Calculated buffer"),
        ]

        for col, (label, value, note) in zip([k1,k2,k3,k4], inventory_cards):
            with col:
                st.markdown(
                    f"""
                    <div class="metric-card">
                        <div class="metric-label">{label}</div>
                        <div class="metric-value">{compact(value)}</div>
                        <div class="metric-note">{note}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<br>", unsafe_allow_html=True)

        wanted = [
            "Store ID",
            "Product ID",
            "Current_Inventory",
            "Average_Daily_Demand",
            "Inventory_Coverage_Days",
            "Reorder_Point",
            "Stockout_Risk",
            "Recommendation",
        ]

        available = [
            c for c in wanted
            if c in risk.columns
        ]

        st.dataframe(
            risk.sort_values(
                "Risk_Score",
                ascending=False
            )[available],
            use_container_width=True,
            hide_index=True,
            height=520,
        )


# ============================================================
# STOCKOUT RISK
# ============================================================

elif st.session_state.page == "Stockout Risk":

    st.markdown(
        '<div class="page-title">Stockout Risk</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Items requiring immediate replenishment based on forecast coverage</div>',
        unsafe_allow_html=True,
    )

    if not risk.empty:

        high = (
            risk["Stockout_Risk"]
            .astype(str)
            .str.lower()
            .eq("high")
            .sum()
            if "Stockout_Risk" in risk.columns
            else 0
        )

        st.markdown(
            f"""
            <div class="alert">
                <b>● &nbsp; {high} high stockout-risk SKUs</b><br>
                <span style="color:#9291a5;">
                    Current inventory coverage averages {avg_coverage:.1f} days.
                    Lead-time assumption in the completed risk model is 7 days.
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        columns = [
            "Store ID",
            "Product ID",
            "Current_Inventory",
            "Average_Daily_Demand",
            "Lead_Time_Days",
            "Lead_Time_Demand",
            "Safety_Stock",
            "Reorder_Point",
            "Inventory_Coverage_Days",
            "Units_At_Risk",
            "Sales_At_Risk",
            "Recommendation",
        ]

        columns = [
            c for c in columns
            if c in risk.columns
        ]

        st.dataframe(
            risk.sort_values(
                "Units_At_Risk",
                ascending=False
            )[columns],
            use_container_width=True,
            hide_index=True,
            height=540,
        )


# ============================================================
# OVERSTOCK & MARKDOWN
# ============================================================

elif st.session_state.page == "Overstock & Markdown":

    st.markdown(
        '<div class="page-title">Overstock & Markdown</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Inventory capital that may be tied up beyond forecast demand</div>',
        unsafe_allow_html=True,
    )

    overstock = (
        safe_sum(risk,"Capital_Locked_Overstock")
        if "Capital_Locked_Overstock" in risk.columns
        else 0
    )

    excess_units = (
        safe_sum(risk,"Excess_Inventory_Units")
        if "Excess_Inventory_Units" in risk.columns
        else 0
    )

    c1, c2, c3 = st.columns(3)

    for col, label, value, note in [
        (c1,"EXCESS INVENTORY",excess_units,"Units"),
        (c2,"CAPITAL LOCKED",overstock,"Current overstock value"),
        (c3,"OVERSTOCK SKUs",
         (
             risk["Overstock_Risk"]
             .astype(str)
             .str.lower()
             .eq("high")
             .sum()
             if "Overstock_Risk" in risk.columns
             else 0
         ),
         "High overstock risk"),
    ]:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">
                        {money(value) if "CAPITAL" in label else compact(value)}
                    </div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    if not risk.empty:

        cols = [
            "Store ID",
            "Product ID",
            "Current_Inventory",
            "Total_Forecast_Demand",
            "Excess_Inventory_Units",
            "Capital_Locked_Overstock",
            "Overstock_Risk",
        ]

        cols = [c for c in cols if c in risk.columns]

        st.dataframe(
            risk.sort_values(
                "Capital_Locked_Overstock",
                ascending=False
            )[cols],
            use_container_width=True,
            hide_index=True,
            height=500,
        )


# ============================================================
# AI RECOMMENDATIONS
# ============================================================

elif st.session_state.page == "AI Recommendations":

    st.markdown(
        '<div class="page-title">Recommendations</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Rule-based inventory actions generated from FORESIGHT risk scoring</div>',
        unsafe_allow_html=True,
    )

    if not risk.empty:

        rec_counts = (
            risk["Recommendation"]
            .astype(str)
            .value_counts()
            if "Recommendation" in risk.columns
            else pd.Series(dtype=int)
        )

        left, right = st.columns([1,2])

        with left:

            fig = go.Figure(
                go.Pie(
                    labels=rec_counts.index,
                    values=rec_counts.values,
                    hole=.68,
                    marker=dict(
                        colors=[
                            "#7865dc",
                            "#61c9a7",
                            "#e56d70",
                            "#e8a45d",
                        ]
                    ),
                    textinfo="percent",
                )
            )

            fig.update_layout(
                height=350,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#a7a6b7", size=9),
                margin=dict(l=0,r=0,t=0,b=0),
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )

        with right:

            columns = [
                "Store ID",
                "Product ID",
                "Current_Inventory",
                "Inventory_Coverage_Days",
                "Risk_Score",
                "Overall_Risk",
                "Recommendation",
                "Rupee_Value_At_Stake",
            ]

            columns = [
                c for c in columns
                if c in risk.columns
            ]

            st.dataframe(
                risk.sort_values(
                    "Rupee_Value_At_Stake",
                    ascending=False
                )[columns].head(20),
                use_container_width=True,
                hide_index=True,
                height=350,
            )


# ============================================================
# MODEL INTELLIGENCE
# ============================================================

elif st.session_state.page == "Model Intelligence":

    st.markdown(
        '<div class="page-title">Model Intelligence</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="page-subtitle">Completed forecast model evaluation and baseline comparison</div>',
        unsafe_allow_html=True,
    )

    # These are the completed project results supplied by the forecasting run.
    c1, c2, c3, c4 = st.columns(4)

    for col, label, value, note in [
        (c1,"MAE","7.35","Improved XGBoost"),
        (c2,"RMSE","8.66","Improved XGBoost"),
        (c3,"R²","0.9936","Improved XGBoost"),
        (c4,"WAPE","5.40%","Improved XGBoost"),
    ]:
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)

    if not baseline_metrics.empty:

        st.markdown(
            '<div class="section-title">Baseline vs Improved Model</div>',
            unsafe_allow_html=True,
        )

        st.dataframe(
            baseline_metrics,
            use_container_width=True,
            hide_index=True,
        )

    if not backtest.empty:

        st.markdown(
            '<div class="section-title">Seasonal-Naive Backtest</div>',
            unsafe_allow_html=True,
        )

        st.dataframe(
            backtest,
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# FALLBACK
# ============================================================

else:
    st.session_state.page = "Dashboard"
    st.rerun()


# ============================================================
# DATA ERROR MESSAGE
# ============================================================

if risk.empty and master.empty:

    st.error(
        "FORESIGHT data files were not found. "
        "Make sure dashboard/app.py is inside the dashboard folder "
        "and your CSV files are inside the project's outputs folder."
    )