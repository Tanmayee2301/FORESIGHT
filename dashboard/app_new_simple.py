import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ------------------------------------------------------------
# FORESIGHT - Demand & Inventory Intelligence Dashboard
# ------------------------------------------------------------

st.set_page_config(
    page_title="FORESIGHT",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- Styling -------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: #171827;
        color: #F5F5FA;
    }

    [data-testid="stSidebar"] {
        background: #202134;
        border-right: 1px solid #303249;
    }

    .block-container {
        padding: 1.5rem 2rem 2rem 2rem;
        max-width: 1450px;
    }

    .brand {
        font-size: 1.35rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.1rem;
    }

    .brand-sub {
        color: #9294A9;
        font-size: 0.75rem;
        margin-bottom: 1.5rem;
    }

    .page-title {
        font-size: 2rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.15rem;
    }

    .page-subtitle {
        color: #9698AE;
        font-size: 0.9rem;
        margin-bottom: 1.3rem;
    }

    .card {
        background: #24263A;
        border: 1px solid #33354B;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        min-height: 105px;
    }

    .card-label {
        color: #9294A9;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    .card-value {
        color: #FFFFFF;
        font-size: 1.55rem;
        font-weight: 700;
        margin-top: 0.35rem;
    }

    .card-note {
        color: #777A91;
        font-size: 0.72rem;
        margin-top: 0.2rem;
    }

    .section-title {
        color: #FFFFFF;
        font-size: 1.05rem;
        font-weight: 600;
        margin: 0.4rem 0 0.7rem 0;
    }

    .info-box {
        background: #24263A;
        border: 1px solid #33354B;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        color: #B9BBC9;
        margin-bottom: 1rem;
    }

    div[data-testid="stMetric"] {
        background: #24263A;
        border: 1px solid #33354B;
        border-radius: 12px;
        padding: 0.8rem;
    }

    div[data-testid="stMetricLabel"] {
        color: #9294A9;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .stButton > button {
        border-radius: 8px;
    }

    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------- Paths ---------------------------

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
OUTPUTS = ROOT / "outputs"

FILES = {
    "risk": OUTPUTS / "risk_scores.csv",
    "future": OUTPUTS / "future_demand_forecast.csv",
    "forecast": OUTPUTS / "forecast_results.csv",
    "baseline": OUTPUTS / "baseline_metrics.csv",
    "backtest": OUTPUTS / "baseline_backtest_results.csv",
    "model": OUTPUTS / "model_metrics.csv",
    "master": OUTPUTS / "foresight_master_data.csv",
    "recommendations": OUTPUTS / "recommendations.csv",
}


@st.cache_data
def load_csv(path):
    """Load a project output CSV safely."""
    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


risk = load_csv(FILES["risk"])
future = load_csv(FILES["future"])
forecast = load_csv(FILES["forecast"])
baseline = load_csv(FILES["baseline"])
backtest = load_csv(FILES["backtest"])
model = load_csv(FILES["model"])
master = load_csv(FILES["master"])
recommendations = load_csv(FILES["recommendations"])

if "Date" in future.columns:
    future["Date"] = pd.to_datetime(future["Date"], errors="coerce")


# ------------------------- Helpers ---------------------------

def number(value):
    return f"{float(value):,.0f}"


def compact(value):
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def money(value):
    return f"₹{float(value):,.0f}"


def total(df, column):
    if column not in df.columns:
        return 0.0
    return pd.to_numeric(df[column], errors="coerce").fillna(0).sum()


def average(df, column):
    if column not in df.columns or df.empty:
        return 0.0
    return pd.to_numeric(df[column], errors="coerce").fillna(0).mean()


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="card">
            <div class="card-label">{label}</div>
            <div class="card-value">{value}</div>
            <div class="card-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def title(text, subtitle):
    st.markdown(f'<div class="page-title">{text}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def chart_layout(fig, height=360):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=25, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#24263A",
        font=dict(color="#AEB0C0"),
        legend=dict(
            orientation="h",
            y=1.08,
            x=1,
            xanchor="right",
        ),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.05)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.05)")
    return fig


# --------------------------- Sidebar -------------------------

with st.sidebar:
    st.markdown('<div class="brand">◆ FORESIGHT</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="brand-sub">DEMAND & INVENTORY INTELLIGENCE</div>',
        unsafe_allow_html=True,
    )

    pages = [
        "Dashboard",
        "Demand Forecast",
        "Sales Analytics",
        "Inventory Risk",
        "Recommendations",
        "Model Performance",
    ]

    page = st.radio("Navigation", pages)

    st.markdown("---")
    st.caption("XGBoost demand forecasting")
    st.caption("Inventory risk scoring")
    st.caption("Planning recommendations")


# ----------------------- Common metrics ----------------------

products = risk["Product ID"].nunique() if "Product ID" in risk.columns else 0
stores = risk["Store ID"].nunique() if "Store ID" in risk.columns else 0
forecast_demand = total(risk, "Total_Forecast_Demand")
inventory = total(risk, "Current_Inventory")
units_at_risk = total(risk, "Units_At_Risk")
sales_at_risk = total(risk, "Sales_At_Risk")
value_at_stake = total(risk, "Rupee_Value_At_Stake")
coverage = average(risk, "Inventory_Coverage_Days")

high_risk = 0
if "Overall_Risk" in risk.columns:
    high_risk = (
        risk["Overall_Risk"].astype(str).str.lower().eq("high").sum()
    )


# --------------------------- Dashboard ----------------------

if page == "Dashboard":
    title(
        "FORESIGHT",
        "Demand planning and inventory command center",
    )

    if risk.empty:
        st.error("Risk data could not be loaded from the outputs folder.")
        st.stop()

    cols = st.columns(6)

    cards = [
        ("PRODUCTS", compact(products), "Products analysed"),
        ("STORES", compact(stores), "Stores analysed"),
        ("30-DAY FORECAST", compact(forecast_demand), "Expected demand units"),
        ("CURRENT INVENTORY", compact(inventory), "Units available"),
        ("HIGH-RISK SKUs", compact(high_risk), "Immediate attention"),
        ("VALUE AT STAKE", money(value_at_stake), "Potential exposure"),
    ]

    for col, (label, value, note) in zip(cols, cards):
        with col:
            metric_card(label, value, note)

    st.write("")

    left, right = st.columns([1.7, 1])

    with left:
        st.markdown('<div class="section-title">Demand vs Inventory by Store</div>',
                    unsafe_allow_html=True)

        store_df = (
            risk.groupby("Store ID", as_index=False)
            .agg(
                Forecast=("Total_Forecast_Demand", "sum"),
                Inventory=("Current_Inventory", "sum"),
            )
            .sort_values("Forecast", ascending=False)
        )

        fig = go.Figure()
        fig.add_bar(
            x=store_df["Store ID"],
            y=store_df["Forecast"],
            name="Forecast",
        )
        fig.add_bar(
            x=store_df["Store ID"],
            y=store_df["Inventory"],
            name="Inventory",
        )
        fig.update_layout(barmode="group")
        st.plotly_chart(
            chart_layout(fig, 390),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with right:
        st.markdown('<div class="section-title">Inventory Risk</div>',
                    unsafe_allow_html=True)

        if "Overall_Risk" in risk.columns:
            risk_counts = risk["Overall_Risk"].value_counts()

            fig = px.pie(
                values=risk_counts.values,
                names=risk_counts.index,
                hole=0.65,
            )
            fig.update_traces(textinfo="percent")
            st.plotly_chart(
                chart_layout(fig, 390),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    st.write("")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "SALES AT RISK",
            money(sales_at_risk),
            "Potential lost sales exposure",
        )

    with c2:
        metric_card(
            "UNITS AT RISK",
            compact(units_at_risk),
            "Potential stockout units",
        )

    with c3:
        metric_card(
            "AVERAGE COVERAGE",
            f"{coverage:.1f} days",
            "Inventory coverage based on forecast",
        )

    st.write("")
    st.markdown('<div class="section-title">Priority Items</div>',
                unsafe_allow_html=True)

    priority_cols = [
        "Store ID",
        "Product ID",
        "Current_Inventory",
        "Total_Forecast_Demand",
        "Risk_Score",
        "Overall_Risk",
        "Recommendation",
    ]
    priority_cols = [c for c in priority_cols if c in risk.columns]

    if priority_cols:
        st.dataframe(
            risk.sort_values(
                "Risk_Score",
                ascending=False,
            )[priority_cols].head(10),
            use_container_width=True,
            hide_index=True,
        )


# ----------------------- Demand Forecast --------------------

elif page == "Demand Forecast":
    title(
        "Demand Forecast",
        "30-day projected demand from the completed forecasting model",
    )

    if future.empty:
        st.error("future_demand_forecast.csv was not found.")
        st.stop()

    filter1, filter2 = st.columns(2)

    with filter1:
        stores_list = ["All Stores"]
        if "Store ID" in future.columns:
            stores_list += sorted(future["Store ID"].astype(str).unique())
        selected_store = st.selectbox("Store", stores_list)

    with filter2:
        products_list = ["All Products"]
        if "Product ID" in future.columns:
            products_list += sorted(future["Product ID"].astype(str).unique())
        selected_product = st.selectbox("Product", products_list)

    df = future.copy()

    if selected_store != "All Stores" and "Store ID" in df.columns:
        df = df[df["Store ID"].astype(str) == selected_store]

    if selected_product != "All Products" and "Product ID" in df.columns:
        df = df[df["Product ID"].astype(str) == selected_product]

    k1, k2, k3 = st.columns(3)

    with k1:
        metric_card(
            "FORECAST RECORDS",
            number(len(df)),
            "Projected observations",
        )

    with k2:
        days = df["Date"].nunique() if "Date" in df.columns else 0
        metric_card(
            "FORECAST HORIZON",
            f"{days} days",
            "Future planning period",
        )

    with k3:
        metric_card(
            "PROJECTED DEMAND",
            compact(total(df, "Predicted_Demand")),
            "Forecast units",
        )

    if "Date" in df.columns and "Predicted_Demand" in df.columns:
        daily = (
            df.groupby("Date", as_index=False)["Predicted_Demand"]
            .sum()
            .sort_values("Date")
        )

        fig = px.line(
            daily,
            x="Date",
            y="Predicted_Demand",
            markers=True,
            title="Projected Demand",
        )

        st.plotly_chart(
            chart_layout(fig, 430),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    st.markdown('<div class="section-title">Forecast Data</div>',
                unsafe_allow_html=True)

    st.dataframe(
        df.head(100),
        use_container_width=True,
        hide_index=True,
    )


# ----------------------- Sales Analytics --------------------

elif page == "Sales Analytics":
    title(
        "Sales Analytics",
        "Historical actual demand compared with model predictions",
    )

    if forecast.empty:
        st.error("forecast_results.csv was not found.")
        st.stop()

    if "Actual_Demand" not in forecast.columns or "Predicted_Demand" not in forecast.columns:
        st.warning("Required demand columns are not available.")
        st.stop()

    actual = pd.to_numeric(forecast["Actual_Demand"], errors="coerce")
    predicted = pd.to_numeric(
        forecast["Predicted_Demand"],
        errors="coerce",
    )

    valid = pd.DataFrame(
        {"Actual": actual, "Predicted": predicted}
    ).dropna()

    mae = np.mean(np.abs(valid["Actual"] - valid["Predicted"]))
    rmse = np.sqrt(
        np.mean((valid["Actual"] - valid["Predicted"]) ** 2)
    )
    correlation = valid["Actual"].corr(valid["Predicted"])
    wape = (
        np.sum(np.abs(valid["Actual"] - valid["Predicted"]))
        / max(np.sum(np.abs(valid["Actual"])), 1)
        * 100
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("MAE", f"{mae:.2f}", "Mean absolute error")

    with c2:
        metric_card("RMSE", f"{rmse:.2f}", "Root mean squared error")

    with c3:
        metric_card(
            "CORRELATION",
            f"{correlation:.3f}",
            "Actual vs predicted",
        )

    with c4:
        metric_card("WAPE", f"{wape:.2f}%", "Aggregate forecast error")

    sample = valid.head(1000).reset_index(drop=True)

    fig = go.Figure()
    fig.add_scatter(
        x=sample.index,
        y=sample["Actual"],
        mode="lines",
        name="Actual",
    )
    fig.add_scatter(
        x=sample.index,
        y=sample["Predicted"],
        mode="lines",
        name="Predicted",
    )

    fig.update_layout(
        title="Actual vs Predicted Demand",
        xaxis_title="Validation Record",
        yaxis_title="Demand",
    )

    st.plotly_chart(
        chart_layout(fig, 430),
        use_container_width=True,
        config={"displayModeBar": False},
    )


# ------------------------ Inventory Risk --------------------

elif page == "Inventory Risk":
    title(
        "Inventory Risk",
        "Stockout and overstock exposure identified by the risk engine",
    )

    if risk.empty:
        st.error("risk_scores.csv was not found.")
        st.stop()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("HIGH-RISK SKUs", compact(high_risk), "Immediate attention")

    with c2:
        metric_card("UNITS AT RISK", compact(units_at_risk), "Potential stockout")

    with c3:
        metric_card("SALES AT RISK", money(sales_at_risk), "Potential exposure")

    with c4:
        metric_card("VALUE AT STAKE", money(value_at_stake), "Business impact")

    st.write("")

    if "Overall_Risk" in risk.columns:
        risk_filter = st.selectbox(
            "Risk Level",
            ["All", "High", "Medium", "Low"],
        )

        filtered = risk.copy()

        if risk_filter != "All":
            filtered = filtered[
                filtered["Overall_Risk"]
                .astype(str)
                .str.lower()
                == risk_filter.lower()
            ]
    else:
        filtered = risk.copy()

    columns = [
        "Store ID",
        "Product ID",
        "Current_Inventory",
        "Average_Daily_Demand",
        "Inventory_Coverage_Days",
        "Lead_Time_Days",
        "Safety_Stock",
        "Reorder_Point",
        "Units_At_Risk",
        "Sales_At_Risk",
        "Overall_Risk",
        "Recommendation",
    ]
    columns = [c for c in columns if c in filtered.columns]

    st.dataframe(
        filtered.sort_values(
            "Risk_Score",
            ascending=False,
        )[columns],
        use_container_width=True,
        hide_index=True,
        height=520,
    )


# ----------------------- Recommendations --------------------

elif page == "Recommendations":
    title(
        "Recommendations",
        "Rule-based inventory actions generated from FORESIGHT risk scoring",
    )

    if risk.empty:
        st.error("Risk data could not be loaded.")
        st.stop()

    if "Recommendation" not in risk.columns:
        st.warning("Recommendation data is not available.")
        st.stop()

    counts = risk["Recommendation"].value_counts()

    left, right = st.columns([1, 1.7])

    with left:
        fig = px.pie(
            values=counts.values,
            names=counts.index,
            hole=0.62,
            title="Recommended Actions",
        )
        fig.update_traces(textinfo="percent")
        st.plotly_chart(
            chart_layout(fig, 360),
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
        columns = [c for c in columns if c in risk.columns]

        st.dataframe(
            risk.sort_values(
                "Risk_Score",
                ascending=False,
            )[columns].head(20),
            use_container_width=True,
            hide_index=True,
            height=360,
        )

    st.markdown('<div class="info-box">'
                '<b>How to use this page:</b> '
                'Prioritize high-risk items, review the suggested action, '
                'and use forecast demand and inventory coverage to support '
                'replenishment or markdown decisions.'
                '</div>',
                unsafe_allow_html=True)


# ----------------------- Model Performance ------------------

elif page == "Model Performance":
    title(
        "Model Performance",
        "Completed XGBoost evaluation and baseline comparison",
    )

    c1, c2, c3, c4 = st.columns(4)

    # Values are the final project results documented in the report.
    with c1:
        metric_card("MAE", "7.35", "Improved XGBoost")

    with c2:
        metric_card("RMSE", "8.66", "Improved XGBoost")

    with c3:
        metric_card("R²", "0.9936", "Improved XGBoost")

    with c4:
        metric_card("WAPE", "5.40%", "Improved XGBoost")

    st.write("")

    if not model.empty:
        st.markdown(
            '<div class="section-title">Model Metrics</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            model,
            use_container_width=True,
            hide_index=True,
        )

    if not baseline.empty:
        st.markdown(
            '<div class="section-title">Baseline Comparison</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            baseline,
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


# -------------------------- Footer ---------------------------

st.markdown("---")
st.caption(
    "FORESIGHT • Demand forecasting • Inventory risk scoring • "
    "Planning recommendations"
)