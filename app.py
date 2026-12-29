from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics import normalize_sales_data


PROJECT_ROOT = Path(__file__).parent
DEMO_DATA_PATH = PROJECT_ROOT / "data" / "sample_sales_demo.csv"

st.set_page_config(
    page_title="Sales KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; }
    [data-testid="stHeader"] { background: rgba(245, 247, 251, .92); }
    [data-testid="stSidebar"] { background: #101b2d; }
    [data-testid="stSidebar"] * { color: #eef4ff; }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e6ebf2;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 4px 16px rgba(24, 39, 75, .04);
    }
    [data-testid="stMetricLabel"] { color: #65738b; }
    [data-testid="stMetricValue"] { color: #14213d; }
    .hero {
        background: linear-gradient(115deg, #10243b 0%, #174e57 100%);
        border-radius: 18px;
        padding: 28px 32px;
        color: #ffffff;
        margin-bottom: 22px;
    }
    .hero h1 { margin: 0 0 6px; color: #ffffff; font-size: 2rem; }
    .hero p { margin: 0; color: #d3e6e5; }
    @media (max-width: 700px) {
        [data-testid="stHorizontalBlock"] { flex-direction: column; gap: 12px; }
        .hero { padding: 22px 20px; }
        .hero h1 { font-size: 1.55rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_demo_data() -> pd.DataFrame:
    return pd.read_csv(DEMO_DATA_PATH)


def format_currency(value: float) -> str:
    return f"${value:,.0f}"


def main() -> None:
    st.sidebar.title("Sales dashboard")
    st.sidebar.caption("Explore your sales performance")
    uploaded_file = st.sidebar.file_uploader(
        "Upload a Kaggle sales CSV",
        type=["csv"],
        help="The Sample Superstore dataset works with its standard column names.",
    )

    if uploaded_file is None:
        raw_data = load_demo_data()
        st.sidebar.info("Showing included demo data. Upload the Kaggle CSV to analyze it.")
    else:
        try:
            raw_data = pd.read_csv(uploaded_file)
        except (UnicodeDecodeError, pd.errors.ParserError, ValueError) as error:
            st.error(f"Could not read this CSV: {error}")
            st.stop()

    try:
        data = normalize_sales_data(raw_data)
    except ValueError as error:
        st.error(str(error))
        st.stop()

    min_date = data["Order Date"].min().date()
    max_date = data["Order Date"].max().date()
    chosen_dates = st.sidebar.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    filtered = data
    if isinstance(chosen_dates, (tuple, list)) and len(chosen_dates) == 2:
        start_date, end_date = chosen_dates
        filtered = filtered[
            filtered["Order Date"].dt.date.between(start_date, end_date)
        ]

    if "Region" in filtered.columns:
        regions = sorted(filtered["Region"].dropna().astype(str).unique())
        selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
        filtered = filtered[filtered["Region"].astype(str).isin(selected_regions)]
    if "Category" in filtered.columns:
        categories = sorted(filtered["Category"].dropna().astype(str).unique())
        selected_categories = st.sidebar.multiselect(
            "Category", categories, default=categories
        )
        filtered = filtered[filtered["Category"].astype(str).isin(selected_categories)]

    st.markdown(
        """
        <div class="hero">
            <h1>Sales KPI Dashboard</h1>
            <p>A clear view of revenue, orders, and product performance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No sales match these filters. Try widening your selections.")
        st.stop()

    order_count = (
        filtered["Order ID"].nunique()
        if "Order ID" in filtered.columns
        else len(filtered)
    )
    average_order_value = filtered["Sales"].sum() / order_count if order_count else 0
    profit_available = "Profit" in filtered.columns and filtered["Profit"].notna().any()

    kpi_columns = st.columns(4)
    kpi_columns[0].metric("Revenue", format_currency(filtered["Sales"].sum()))
    kpi_columns[1].metric(
        "Orders" if "Order ID" in filtered.columns else "Transactions",
        f"{order_count:,}",
    )
    kpi_columns[2].metric("Average order value", format_currency(average_order_value))
    if profit_available:
        profit = filtered["Profit"].sum()
        margin = profit / filtered["Sales"].sum() if filtered["Sales"].sum() else 0
        kpi_columns[3].metric("Profit", format_currency(profit), f"{margin:.1%} margin")
    elif "Quantity" in filtered.columns:
        kpi_columns[3].metric("Units sold", f"{filtered['Quantity'].sum():,.0f}")
    else:
        kpi_columns[3].metric("Date range", f"{min_date:%b %Y} – {max_date:%b %Y}")

    st.markdown("### Performance")
    chart_columns = st.columns((1.6, 1))

    monthly = (
        filtered.assign(Month=filtered["Order Date"].dt.to_period("M").dt.to_timestamp())
        .groupby("Month", as_index=False)["Sales"]
        .sum()
    )
    sales_chart = px.area(
        monthly,
        x="Month",
        y="Sales",
        title="Revenue over time",
        color_discrete_sequence=["#168a83"],
    )
    sales_chart.update_traces(line_width=3, fillcolor="rgba(22, 138, 131, 0.12)")
    sales_chart.update_layout(
        margin=dict(l=12, r=12, t=54, b=12),
        paper_bgcolor="white",
        plot_bgcolor="white",
        yaxis_title="Revenue",
        xaxis_title=None,
        hovermode="x unified",
    )
    chart_columns[0].plotly_chart(sales_chart, width="stretch")

    if "Category" in filtered.columns:
        category_sales = (
            filtered.groupby("Category", as_index=False)["Sales"]
            .sum()
            .sort_values("Sales", ascending=True)
        )
        category_chart = px.bar(
            category_sales,
            x="Sales",
            y="Category",
            orientation="h",
            title="Revenue by category",
            color_discrete_sequence=["#f0a44b"],
        )
        category_chart.update_layout(
            margin=dict(l=12, r=12, t=54, b=12),
            paper_bgcolor="white",
            plot_bgcolor="white",
            xaxis_title="Revenue",
            yaxis_title=None,
        )
        chart_columns[1].plotly_chart(category_chart, width="stretch")
    else:
        chart_columns[1].info("Add a Category column to see category performance.")

    if "Region" in filtered.columns:
        st.markdown("### Regional breakdown")
        region_sales = (
            filtered.groupby("Region", as_index=False)["Sales"]
            .sum()
            .sort_values("Sales", ascending=False)
        )
        region_chart = px.bar(
            region_sales,
            x="Region",
            y="Sales",
            color="Region",
            title="Revenue by region",
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        region_chart.update_layout(
            showlegend=False,
            margin=dict(l=12, r=12, t=54, b=12),
            paper_bgcolor="white",
            plot_bgcolor="white",
            yaxis_title="Revenue",
        )
        st.plotly_chart(region_chart, width="stretch")

    if "Product Name" in filtered.columns:
        st.markdown("### Top products")
        top_products = (
            filtered.groupby("Product Name", as_index=False)["Sales"]
            .sum()
            .sort_values("Sales", ascending=False)
            .head(10)
        )
        st.dataframe(
            top_products.style.format({"Sales": "${:,.2f}"}),
            width="stretch",
            hide_index=True,
        )

    st.download_button(
        "Download filtered data",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="sales_kpi_filtered.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
