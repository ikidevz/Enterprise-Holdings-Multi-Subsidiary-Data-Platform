import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_D")
st.set_page_config(
    page_title="🏭 Enterprise Industries Corp — SUB_D", layout="wide")
st.header("🏭 Enterprise Industries Corp — SUB_D")

kpis = run_query("""
    select sum(order_value_php) as order_value, sum(order_qty) as total_qty,
           count(distinct order_business_key) as order_count,
           avg(order_value_php) as avg_order_value,
           sum(case when status = 'closed' then 1 else 0 end) * 100.0 / count(*) as fulfillment_pct
    from marts.fct_orders
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Order Value (MTD)", f"₱{kpis['order_value'][0]:,.0f}")
c2.metric("Total Qty Ordered", f"{kpis['total_qty'][0]:,.0f}")
c3.metric("Order Count", f"{kpis['order_count'][0]:,.0f}")
c4.metric("Avg Order Value", f"₱{kpis['avg_order_value'][0]:,.2f}")
c5.metric("Fulfillment Rate", f"{kpis['fulfillment_pct'][0]:.1f}%")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Order Value by Plant")
    by_plant = run_query(
        "select plant, sum(order_value_php) as value from marts.fct_orders group by 1 order by 2 desc")
    st.plotly_chart(px.bar(by_plant, x="plant", y="value",
                    color="plant"), use_container_width=True)
with right:
    section_header("Order Status Breakdown")
    by_status = run_query(
        "select status, count(*) as orders from marts.fct_orders group by 1")
    st.plotly_chart(px.pie(by_status, names="status",
                    values="orders", hole=0.4), use_container_width=True)

section_header("Order Trend")
trend = run_query(
    "select order_date, sum(order_value_php) as value from marts.fct_orders group by 1 order by 1")
st.plotly_chart(px.line(trend, x="order_date", y="value"),
                use_container_width=True)

section_header("Order Value by Customer Industry",
               "Resolvable now that fct_orders carries a real customer_key")
by_industry = run_query("""
    select c.industry, sum(o.order_value_php) as value
    from marts.fct_orders o
    join marts.dim_customer c on c.customer_key = o.customer_key
    group by 1 order by 2 desc
""")
st.plotly_chart(px.bar(by_industry, x="industry", y="value",
                color="industry"), use_container_width=True)

section_header("Top 20 Highest Under-Fulfillment-Risk Orders",
               "From the order fulfillment risk notebook (§11b of the DS Blueprint)")
top_risk = run_query("""
    select o.order_business_key, o.plant, o.order_qty, o.order_value_php, o.status, s.score
    from marts.fct_orders o
    join ml.ml_scores s on s.entity_key = o.order_business_key and s.model_name = 'order_fulfillment_risk'
    order by s.score desc limit 20
""")
st.dataframe(top_risk, use_container_width=True)
download_csv_button(top_risk, "sub_d_top_fulfillment_risk.csv")

section_header("Order Drill-Down")
drill = run_query(
    "select * from marts.fct_orders order by order_date desc limit 1000")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_d_orders_detail.csv")
