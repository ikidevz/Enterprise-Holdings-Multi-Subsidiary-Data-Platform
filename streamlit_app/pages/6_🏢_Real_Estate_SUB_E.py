import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_E")
st.set_page_config(
    page_title="🏢 Enterprise Land & Properties — SUB_E", layout="wide")
st.header("🏢 Enterprise Land & Properties — SUB_E")

kpis = run_query("""
    select sum(monthly_rent_php) as monthly_rent, count(*) as active_leases,
           sum(case when end_date <= dateadd('month', 3, current_date()) then 1 else 0 end) as expiring_soon,
           avg(monthly_rent_php) as avg_rent,
           sum(annual_rent_php) as annual_rent_roll
    from marts.fct_leases where status = 'ACTIVE'
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Monthly Rent Roll", f"₱{kpis['monthly_rent'][0]:,.0f}")
c2.metric("Active Leases", f"{kpis['active_leases'][0]:,.0f}")
c3.metric("Expiring in 3 Months", f"{kpis['expiring_soon'][0]:,.0f}")
c4.metric("Avg Rent / Lease", f"₱{kpis['avg_rent'][0]:,.2f}")
c5.metric("Annual Rent Roll", f"₱{kpis['annual_rent_roll'][0]:,.0f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Rent Mix by Unit Type")
    by_type = run_query(
        "select unit_type, sum(monthly_rent_php) as rent from marts.fct_leases group by 1")
    st.plotly_chart(px.pie(by_type, names="unit_type",
                    values="rent", hole=0.4), use_container_width=True)
with right:
    section_header("Rent Roll by City")
    by_city = run_query(
        "select city, sum(monthly_rent_php) as rent from marts.fct_leases group by 1 order by 2 desc limit 10")
    st.plotly_chart(px.bar(by_city, x="city", y="rent",
                    color="city"), use_container_width=True)

section_header("Lease Expiry Pipeline (next 12 months)")
expiry = run_query("""
    select date_trunc('month', end_date) as expiry_month, count(*) as leases_expiring, sum(monthly_rent_php) as rent_at_risk
    from marts.fct_leases where status = 'ACTIVE' and end_date <= dateadd('month', 12, current_date())
    group by 1 order by 1
""")
st.plotly_chart(px.bar(expiry, x="expiry_month",
                y="rent_at_risk"), use_container_width=True)

section_header("Rent Roll by Tenant Business Type",
               "Resolvable now that fct_leases carries a real customer_key")
by_biz_type = run_query("""
    select c.business_type, sum(l.monthly_rent_php) as rent
    from marts.fct_leases l
    join marts.dim_customer c on c.customer_key = l.customer_key
    where l.status = 'ACTIVE'
    group by 1 order by 2 desc
""")
st.plotly_chart(px.bar(by_biz_type, x="business_type", y="rent",
                color="business_type"), use_container_width=True)

section_header("Tenant Renewal Likelihood",
               "From the lease renewal notebook (§11c of the DS Blueprint) — top 20 tenants most likely to renew")
top_renewal = run_query("""
    select c.customer_name as tenant_name, c.business_type, s.score as renewal_likelihood
    from marts.dim_customer c
    join ml.ml_scores s on s.entity_key = c.customer_key::varchar and s.model_name = 'lease_renewal_likelihood'
    order by s.score desc limit 20
""")
st.dataframe(top_renewal, use_container_width=True)
download_csv_button(top_renewal, "sub_e_top_renewal_likelihood.csv")

section_header("Lease Drill-Down")
drill = run_query(
    "select * from marts.fct_leases order by end_date limit 1000")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_e_leases_detail.csv")
