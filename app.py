"""
BIDM - Assignment 3: Executive BI Dashboard
Superstore Sales Analysis
Run with:  streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ------------------------------------------------------------------
# Page setup (must be the first Streamlit command)
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Superstore Executive Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Superstore Executive Dashboard")
st.caption("BIDM Assignment 3 - retail sales analysis, 2015-2018")


# ------------------------------------------------------------------
# 1. Load the data (relative path + caching, as required)
# ------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/superstore.csv")  # relative path: works locally AND on Streamlit Cloud
    df = df.dropna(subset=["Order Date", "Region", "Category", "Segment", "Sales", "Profit"])
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
    df = df.sort_values("Order Date")
    return df


df = load_data()


# ------------------------------------------------------------------
# 2. Sidebar filters (4 filters: date range + 3 multiselects)
# ------------------------------------------------------------------
st.sidebar.header("🔎 Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", options=sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
segments = st.sidebar.multiselect(
    "Customer segment", options=sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique())
)

# Apply the filters
mask = (
    df["Region"].isin(regions)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
)
if len(date_range) == 2:  # date_input returns a tuple; a single pick means the user is still choosing
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    mask &= df["Order Date"].between(start, end)

filtered = df[mask]

# Empty-state handling: stop gracefully instead of crashing on empty charts
if filtered.empty:
    st.warning("⚠️ No data matches the selected filters. Please widen your selection.")
    st.stop()


# ------------------------------------------------------------------
# 3. KPI cards (5 cards, with deltas vs. the previous equal-length period)
# ------------------------------------------------------------------
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales else 0
total_orders = filtered["Order ID"].nunique()
avg_discount = filtered["Discount"].mean() * 100

# Previous period = the same number of days right before the selected range
delta_sales, delta_profit, delta_orders = None, None, None
if len(date_range) == 2:
    period_days = (end - start).days + 1
    prev_start = start - pd.Timedelta(days=period_days)
    prev_end = start - pd.Timedelta(days=1)
    prev = df[
        df["Order Date"].between(prev_start, prev_end)
        & df["Region"].isin(regions)
        & df["Category"].isin(categories)
        & df["Segment"].isin(segments)
    ]
    if not prev.empty:
        delta_sales = total_sales - prev["Sales"].sum()
        delta_profit = total_profit - prev["Profit"].sum()
        delta_orders = total_orders - prev["Order ID"].nunique()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${total_sales:,.0f}",
          f"{delta_sales:+,.0f} vs prev. period" if delta_sales is not None else None)
c2.metric("Total Profit", f"${total_profit:,.0f}",
          f"{delta_profit:+,.0f} vs prev. period" if delta_profit is not None else None)
c3.metric("Profit Margin", f"{profit_margin:.1f}%")
c4.metric("Orders", f"{total_orders:,}",
          f"{delta_orders:+,} vs prev. period" if delta_orders is not None else None)
c5.metric("Avg. Discount", f"{avg_discount:.1f}%")

st.divider()


# ------------------------------------------------------------------
# 4. Automated insight callout (computed from the filtered data)
# ------------------------------------------------------------------
cat_profit = filtered.groupby("Category")["Profit"].sum()
top_category = cat_profit.idxmax()
worst_sub = filtered.groupby("Sub-Category")["Profit"].sum().idxmin()
worst_sub_profit = filtered.groupby("Sub-Category")["Profit"].sum().min()
top_region = filtered.groupby("Region")["Sales"].sum().idxmax()

if worst_sub_profit < 0:
    insight = (
        f"💡 **Auto insight:** {top_category} is the most profitable category and the "
        f"{top_region} region leads in sales. However, **{worst_sub}** is losing money "
        f"(${worst_sub_profit:,.0f} profit) - review its discounting and pricing."
    )
else:
    insight = (
        f"💡 **Auto insight:** {top_category} is the most profitable category and the "
        f"{top_region} region leads in sales. All sub-categories are profitable in the "
        f"current selection."
    )
st.info(insight)


# ------------------------------------------------------------------
# 5. Interactive Plotly visuals (trend / comparison / relationship)
# ------------------------------------------------------------------
left, right = st.columns(2)

with left:
    # (1) TREND: monthly sales over time
    monthly = (
        filtered.set_index("Order Date").resample("ME")["Sales"].sum().reset_index()
    )
    fig_trend = px.line(
        monthly, x="Order Date", y="Sales",
        title="Monthly Sales Trend", markers=True,
    )
    fig_trend.update_layout(yaxis_title="Sales ($)", xaxis_title="")
    st.plotly_chart(fig_trend, width="stretch")

with right:
    # (2) COMPARISON: sales & profit by category
    cat = filtered.groupby("Category", as_index=False)[["Sales", "Profit"]].sum()
    fig_cat = px.bar(
        cat, x="Category", y=["Sales", "Profit"], barmode="group",
        title="Sales vs Profit by Category",
    )
    fig_cat.update_layout(yaxis_title="Amount ($)", xaxis_title="")
    st.plotly_chart(fig_cat, width="stretch")

# (3) RELATIONSHIP: discount vs profit per sub-category (bubble = sales volume)
sub = (
    filtered.groupby("Sub-Category", as_index=False)
    .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Discount=("Discount", "mean"))
)
fig_scatter = px.scatter(
    sub, x="Discount", y="Profit", size="Sales", color="Sub-Category",
    title="Discount vs Profit by Sub-Category (bubble size = sales)",
    hover_name="Sub-Category",
)
fig_scatter.update_layout(xaxis_tickformat=".0%", yaxis_title="Profit ($)", showlegend=False)
st.plotly_chart(fig_scatter, width="stretch")

# (4) DRILLDOWN: treemap Region > State by sales
fig_tree = px.treemap(
    filtered, path=["Region", "State"], values="Sales",
    title="Sales Drilldown: Region → State",
)
st.plotly_chart(fig_tree, width="stretch")


# ------------------------------------------------------------------
# 6. Download the filtered data as CSV
# ------------------------------------------------------------------
st.divider()
st.subheader("⬇️ Export")
st.download_button(
    label="Download filtered data as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)

with st.expander("Preview filtered data"):
    st.dataframe(filtered.head(100), width="stretch")
