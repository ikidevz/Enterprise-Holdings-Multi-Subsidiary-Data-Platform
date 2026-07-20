import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import date_range_sidebar, section_header, download_csv_button

require_subsidiary_access("SUB_B")
st.set_page_config(
    page_title="🚚 Enterprise Logistics & Freight — SUB_B", layout="wide")
st.header("🚚 Enterprise Logistics & Freight — SUB_B")

start, end = date_range_sidebar(default_days=90, key_prefix="sub_b")

kpis = run_query(f"""
    select avg(delay_days) as avg_delay,
           sum(case when delay_days <= 0 then 1 else 0 end) * 100.0 / count(*) as on_time_pct,
           sum(freight_revenue) as freight_revenue,
           sum(total_revenue) as total_revenue,
           count(distinct shipment_business_key) as shipment_count
    from marts.fct_shipments where ship_date between '{start}' and '{end}'
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Avg Delay (days)", f"{kpis['avg_delay'][0]:.1f}")
c2.metric("On-Time %", f"{kpis['on_time_pct'][0]:.1f}%")
c3.metric("Freight Revenue", f"₱{kpis['freight_revenue'][0]:,.0f}")
c4.metric("Total Revenue", f"₱{kpis['total_revenue'][0]:,.0f}")
c5.metric("Shipments", f"{kpis['shipment_count'][0]:,.0f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Average Delay Trend")
    trend = run_query(f"""
        select ship_date, avg(delay_days) as avg_delay from marts.fct_shipments
        where ship_date between '{start}' and '{end}' group by 1 order by 1
    """)
    st.plotly_chart(px.line(trend, x="ship_date", y="avg_delay"),
                    use_container_width=True)
with right:
    section_header("Revenue by Service Type")
    by_service = run_query(f"""
        select service_type, sum(total_revenue) as revenue from marts.fct_shipments
        where ship_date between '{start}' and '{end}' group by 1 order by 2 desc
    """)
    st.plotly_chart(px.bar(by_service, x="service_type", y="revenue",
                    color="service_type"), use_container_width=True)

section_header("Delay Distribution")
dist = run_query(f"""
    select delay_days from marts.fct_shipments where ship_date between '{start}' and '{end}'
""")
st.plotly_chart(px.histogram(dist, x="delay_days", nbins=20),
                use_container_width=True)

section_header("Revenue by Client Industry",
               "Now resolvable since fct_shipments carries a real customer_key")
by_industry = run_query(f"""
    select c.industry, sum(s.total_revenue) as revenue
    from marts.fct_shipments s
    join marts.dim_customer c on c.customer_key = s.customer_key
    where s.ship_date between '{start}' and '{end}'
    group by 1 order by 2 desc
""")
st.plotly_chart(px.bar(by_industry, x="industry", y="revenue",
                color="industry"), use_container_width=True)

section_header("Shipment Drill-Down")
drill = run_query(f"""
    select * from marts.fct_shipments where ship_date between '{start}' and '{end}'
    order by ship_date desc limit 1000
""")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_b_shipments_detail.csv")
