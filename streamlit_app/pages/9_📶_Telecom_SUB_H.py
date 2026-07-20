import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_H")
st.set_page_config(
    page_title="📶 Enterprise Telecom & Digital — SUB_H", layout="wide")
st.header("📶 Enterprise Telecom & Digital — SUB_H")

kpis = run_query("""
    select avg(amount_php) as arpu, sum(usage_quantity) as total_gb,
           sum(amount_php) as billed_revenue,
           count(distinct billing_account_key) as active_subscribers,
           avg(usage_quantity) as avg_gb_per_subscriber
    from marts.fct_recurring_billing
    where subsidiary_code = 'SUB_H' and date_trunc('month', billing_period) = date_trunc('month', current_date())
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("ARPU", f"₱{kpis['arpu'][0]:,.2f}")
c2.metric("Total GB Consumed", f"{kpis['total_gb'][0]:,.0f}")
c3.metric("Billed Revenue (MTD)", f"₱{kpis['billed_revenue'][0]:,.0f}")
c4.metric("Active Subscribers", f"{kpis['active_subscribers'][0]:,.0f}")
c5.metric("Avg GB / Subscriber", f"{kpis['avg_gb_per_subscriber'][0]:,.1f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Average Data Usage Trend")
    trend = run_query("""
        select billing_period, avg(usage_quantity) as avg_gb from marts.fct_recurring_billing
        where subsidiary_code = 'SUB_H' group by 1 order by 1
    """)
    st.plotly_chart(px.line(trend, x="billing_period",
                    y="avg_gb"), use_container_width=True)
with right:
    section_header("Revenue by Plan Type")
    by_plan = run_query("""
        select plan_class as plan_type, sum(amount_php) as revenue
        from marts.fct_recurring_billing where subsidiary_code = 'SUB_H' group by 1
    """)
    st.plotly_chart(px.bar(by_plan, x="plan_type", y="revenue",
                    color="plan_type"), use_container_width=True)

section_header("Predicted Churn Risk")
churn = run_query(
    "select avg(score) as avg_churn_risk from ml.ml_scores where model_name = 'utility_churn_sub_h'")
st.metric("Avg Predicted Churn Risk", f"{churn['avg_churn_risk'][0]:.1%}")

section_header("Flagged Billing Anomalies",
               "From the utility anomaly detection notebook (§11e of the DS Blueprint)")
anomalies = run_query("""
    select b.billing_account_key, b.billing_period, b.usage_quantity, b.amount_php
    from marts.fct_recurring_billing b
    join ml.ml_scores s on s.entity_key = b.billing_account_key and s.model_name = 'billing_anomaly_sub_h'
    where b.subsidiary_code = 'SUB_H' and s.score = 1
    order by b.billing_period desc limit 20
""")
st.dataframe(anomalies, use_container_width=True)
download_csv_button(anomalies, "sub_h_flagged_anomalies.csv")

section_header("Usage Drill-Down")
drill = run_query("""
    select * from marts.fct_recurring_billing where subsidiary_code = 'SUB_H' order by billing_period desc limit 1000
""")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_h_telco_usage_detail.csv")
