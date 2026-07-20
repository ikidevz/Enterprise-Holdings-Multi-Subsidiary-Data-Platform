import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import date_range_sidebar, section_header, download_csv_button

require_subsidiary_access("SUB_A")
st.set_page_config(
    page_title="🏬 Enterprise Retail Group", layout="wide")


st.header("🏬 Enterprise Retail Group — SUB_A")

start, end = date_range_sidebar(default_days=90, key_prefix="sub_a")

kpis = run_query(f"""
    select sum(net_sales) as revenue, count(distinct sales_business_key) as orders,
           avg(net_sales) as avg_order_value,
           sum(qty) as units_sold,
           sum(net_sales * discount_pct / 100) as discount_given
    from marts.fct_sales
    where order_date between '{start}' and '{end}'
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", f"₱{kpis['revenue'][0]:,.0f}")
c2.metric("Orders", f"{kpis['orders'][0]:,.0f}")
c3.metric("Avg Order Value", f"₱{kpis['avg_order_value'][0]:,.2f}")
c4.metric("Units Sold", f"{kpis['units_sold'][0]:,.0f}")
c5.metric("Discounts Given", f"₱{kpis['discount_given'][0]:,.0f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Daily Sales Trend")
    trend = run_query(f"""
        select order_date, sum(net_sales) as revenue from marts.fct_sales
        where order_date between '{start}' and '{end}' group by 1 order by 1
    """)
    st.plotly_chart(px.line(trend, x="order_date", y="revenue"),
                    use_container_width=True)
with right:
    section_header("Revenue by Category")
    by_cat = run_query(f"""
        select category, sum(net_sales) as revenue from marts.fct_sales
        where order_date between '{start}' and '{end}' group by 1 order by 2 desc
    """)
    st.plotly_chart(px.bar(by_cat, x="category", y="revenue",
                    color="category"), use_container_width=True)

section_header("Channel Mix")
by_channel = run_query(f"""
    select channel, sum(net_sales) as revenue from marts.fct_sales
    where order_date between '{start}' and '{end}' group by 1
""")
st.plotly_chart(px.pie(by_channel, names="channel",
                values="revenue", hole=0.4), use_container_width=True)

section_header("30-Day Revenue Forecast",
               "From the retail demand forecasting notebook (§11a of the DS Blueprint)")
forecast = run_query("""
    select forecast_date, forecast_value from ml.demand_forecast
    where subsidiary_code = 'SUB_A' and metric_name = 'revenue_php'
    order by forecast_date
""")
st.plotly_chart(px.line(forecast, x="forecast_date",
                y="forecast_value"), use_container_width=True)

section_header("Transaction Drill-Down")
drill = run_query(f"""
    select * from marts.fct_sales where order_date between '{start}' and '{end}'
    order by order_date desc limit 1000
""")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_a_sales_detail.csv")
