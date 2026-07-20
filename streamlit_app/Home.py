import os
import streamlit as st
import plotly.express as px

from src.db import run_query
from src.components import kpi_card, freshness_caption, section_header, download_csv_button
from src.queries import (
    Q_GROUP_KPIS,
    Q_SECTOR_ROLLUP,
    Q_LAST_REFRESH,
    Q_GROUP_MONTHLY_TREND,
    Q_GROUP_YOY
)

st.set_page_config(page_title="Enterprise Data Platform", layout="wide")
st.title("Enterprise Holdings — Group Executive Dashboard")
freshness_caption(run_query)

kpis = run_query(Q_GROUP_KPIS)
last_refresh = run_query(Q_LAST_REFRESH)
col1, col2, col3, col4 = st.columns(4)
kpi_card(col1, "Group Revenue (MTD)",
         kpis["group_revenue_mtd"][0], fmt="₱{:,.0f}")
kpi_card(col2, "Active Customers (Group)",
         kpis["active_customers"][0], fmt="{:,.0f}")
kpi_card(col3, "Sectors Reporting",
         kpis["sectors_reporting"][0], fmt="{:.0f} / 10")
kpi_card(col4, "Data Freshness",
         last_refresh["last_gold_refresh"][0], fmt="{}")

st.divider()

left, right = st.columns(2)
with left:
    section_header("Revenue by Sector Cluster",
                   "Current month, all 10 subsidiaries")
    sector_df = run_query(Q_SECTOR_ROLLUP)
    st.plotly_chart(
        px.bar(sector_df, x="sector_cluster",
               y="revenue_php", color="sector_cluster"),
        use_container_width=True,
    )
with right:
    section_header("Monthly Revenue Trend", "Last 12+ months, by subsidiary — now reads the pre-aggregated fct_group_consolidated_monthly (§3.9) instead of aggregating full transaction-grain data on every page load")
    trend_df = run_query(Q_GROUP_MONTHLY_TREND)
    st.plotly_chart(
        px.line(trend_df, x="month", y="revenue_php", color="subsidiary_code"),
        use_container_width=True,
    )

st.divider()

# --- Year-over-year comparison ---
section_header("Year-over-Year Comparison",
               "This month vs. the same month last year, by subsidiary")
yoy_df = run_query(Q_GROUP_YOY)
yoy_df["yoy_growth_pct"] = (
    (yoy_df["this_month"] - yoy_df["last_year_month"]) /
    yoy_df["last_year_month"].replace(0, 1) * 100
)
st.dataframe(
    yoy_df.style.format({"this_month": "₱{:,.0f}",
                        "last_year_month": "₱{:,.0f}", "yoy_growth_pct": "{:.1f}%"}),
    use_container_width=True,
)
download_csv_button(yoy_df, "group_yoy_comparison.csv")

st.divider()

# --- Sector treemap (moved up from the dedicated page as a preview; full detail lives in Group Overview) ---
section_header("Group Composition",
               "Click through to 📊 Group Overview for the full drill-down")
treemap_df = run_query("""
    select g.sector_cluster, g.subsidiary_name, sum(f.revenue_php) as revenue_php
    from marts.fct_group_consolidated f
    join marts.dim_group_entity g on g.subsidiary_code = f.subsidiary_code
    group by 1,2
""")
st.plotly_chart(
    px.treemap(treemap_df, path=["sector_cluster",
               "subsidiary_name"], values="revenue_php"),
    use_container_width=True,
)
