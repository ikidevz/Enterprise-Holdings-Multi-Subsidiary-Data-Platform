import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_G")
st.set_page_config(
    page_title="💧 Enterprise Aqua Utilities — SUB_G", layout="wide")
st.header("💧 Enterprise Aqua Utilities — SUB_G")

kpis = run_query("""
    select sum(amount_php) as billed_revenue, sum(usage_quantity) as total_cbm,
           avg(amount_php / nullif(usage_quantity,0)) as avg_rate_per_cbm,
           count(distinct billing_account_key) as active_accounts,
           avg(usage_quantity) as avg_cbm_per_account
    from marts.fct_recurring_billing
    where subsidiary_code = 'SUB_G' and date_trunc('month', billing_period) = date_trunc('month', current_date())
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Billed Revenue (MTD)", f"₱{kpis['billed_revenue'][0]:,.0f}")
c2.metric("Total m³ Consumed", f"{kpis['total_cbm'][0]:,.0f}")
c3.metric("Avg Rate / m³", f"₱{kpis['avg_rate_per_cbm'][0]:.2f}")
c4.metric("Active Accounts", f"{kpis['active_accounts'][0]:,.0f}")
c5.metric("Avg m³ / Account", f"{kpis['avg_cbm_per_account'][0]:,.1f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Monthly Consumption Trend")
    trend = run_query("""
        select billing_period, sum(usage_quantity) as cbm from marts.fct_recurring_billing
        where subsidiary_code = 'SUB_G' group by 1 order by 1
    """)
    st.plotly_chart(px.line(trend, x="billing_period",
                    y="cbm"), use_container_width=True)
with right:
    section_header("Revenue by Tariff Class")
    by_tariff = run_query("""
        select plan_class as tariff_class, sum(amount_php) as revenue
        from marts.fct_recurring_billing where subsidiary_code = 'SUB_G' group by 1
    """)
    st.plotly_chart(px.pie(by_tariff, names="tariff_class",
                    values="revenue", hole=0.4), use_container_width=True)

section_header("Predicted Churn Risk")
churn = run_query(
    "select avg(score) as avg_churn_risk from ml.ml_scores where model_name = 'utility_churn_sub_g'")
st.metric("Avg Predicted Churn Risk", f"{churn['avg_churn_risk'][0]:.1%}")

section_header("Flagged Billing Anomalies",
               "From the utility anomaly detection notebook (§11e of the DS Blueprint)")
anomalies = run_query("""
    select b.billing_account_key, b.billing_period, b.usage_quantity, b.amount_php
    from marts.fct_recurring_billing b
    join ml.ml_scores s on s.entity_key = b.billing_account_key and s.model_name = 'billing_anomaly_sub_g'
    where b.subsidiary_code = 'SUB_G' and s.score = 1
    order by b.billing_period desc limit 20
""")
st.dataframe(anomalies, use_container_width=True)
download_csv_button(anomalies, "sub_g_flagged_anomalies.csv")

section_header("Billing Drill-Down")
drill = run_query("""
    select * from marts.fct_recurring_billing where subsidiary_code = 'SUB_G' order by billing_period desc limit 1000
""")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_g_water_billing_detail.csv")
