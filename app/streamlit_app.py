"""Multi-page Business Intelligence dashboard."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.transform import load_star
from src.analysis import kpis, sales_by_period, yoy_growth, by_dim

st.set_page_config(page_title="BI Dashboard", page_icon="📊", layout="wide")


@st.cache_data(show_spinner="Loading star schema...")
def _load() -> pd.DataFrame:
    return load_star()


try:
    df = _load()
except Exception as e:
    st.error(f"Couldn't load data: {e}. Run `python data/generate_data.py` then `python -m src.data_loader`.")
    st.stop()

st.title("📊 Business Intelligence Dashboard")
st.caption("Star-schema analytics · Revenue · Profit · Growth · Segment mix")

# Global filters
st.sidebar.header("Filters")
years = sorted(df["year"].unique())
sel_years = st.sidebar.multiselect("Year", years, default=years)
countries = sorted(df["country"].unique())
sel_countries = st.sidebar.multiselect("Country", countries, default=countries)
segments = sorted(df["segment"].unique())
sel_segments = st.sidebar.multiselect("Product Segment", segments, default=segments)

f = df[df["year"].isin(sel_years) & df["country"].isin(sel_countries) & df["segment"].isin(sel_segments)]
if f.empty:
    st.warning("No rows match current filters.")
    st.stop()

page = st.sidebar.radio("Page", ["Overview", "Products", "Regions", "Trends"])

k = kpis(f)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", f"₹{k.revenue:,.0f}")
c2.metric("Profit", f"₹{k.profit:,.0f}")
c3.metric("Margin %", f"{k.margin_pct:.1f}%")
c4.metric("Orders", f"{k.orders:,}")
c5.metric("AOV", f"₹{k.aov:,.0f}")
st.divider()

if page == "Overview":
    colA, colB = st.columns(2)
    with colA:
        st.subheader("Monthly Revenue")
        mr = sales_by_period(f, "month")
        st.plotly_chart(px.line(mr, x="month", y="revenue", markers=True), use_container_width=True)
    with colB:
        st.subheader("Revenue by Country")
        cc = by_dim(f, "country")
        st.plotly_chart(px.bar(cc, x="country", y="revenue", color="country", text_auto=".2s"),
                        use_container_width=True)

elif page == "Products":
    colA, colB = st.columns(2)
    with colA:
        st.subheader("Revenue by Segment")
        seg = by_dim(f, "segment")
        st.plotly_chart(px.pie(seg, names="segment", values="revenue", hole=0.4), use_container_width=True)
    with colB:
        st.subheader("Revenue by Category")
        cat = by_dim(f, "category")
        st.plotly_chart(px.treemap(cat, path=["category"], values="revenue", color="margin_pct",
                                   color_continuous_scale="RdYlGn"), use_container_width=True)
    st.subheader("Top 15 Products")
    tp = by_dim(f, "product_name").head(15)
    st.plotly_chart(px.bar(tp, x="revenue", y="product_name", orientation="h", text_auto=".2s",
                           height=500), use_container_width=True)

elif page == "Regions":
    st.subheader("Region Performance")
    rg = by_dim(f, "region")
    st.dataframe(rg.style.format({"revenue": "₹{:,.0f}", "profit": "₹{:,.0f}", "margin_pct": "{:.1f}%"}),
                 use_container_width=True)
    st.plotly_chart(px.bar(rg, x="region", y="revenue", color="margin_pct",
                           color_continuous_scale="Blues", text_auto=".2s"),
                    use_container_width=True)

else:  # Trends
    colA, colB = st.columns(2)
    with colA:
        st.subheader("Year-over-Year Growth")
        y = yoy_growth(f)
        st.dataframe(y.style.format({"net_revenue": "₹{:,.0f}", "yoy_pct": "{:+.2f}%"}),
                     use_container_width=True)
        st.plotly_chart(px.bar(y, x="year", y="yoy_pct", text_auto=".1f"), use_container_width=True)
    with colB:
        st.subheader("Quarterly Revenue")
        q = sales_by_period(f, "quarter")
        st.plotly_chart(px.area(q, x="quarter", y="revenue"), use_container_width=True)

st.caption("Built by Sahil Bhalerao · Star Schema · SQL · Pandas · DAX-equivalent KPIs · Streamlit")
