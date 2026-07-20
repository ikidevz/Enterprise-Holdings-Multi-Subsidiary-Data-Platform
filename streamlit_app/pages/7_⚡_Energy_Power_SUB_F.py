import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_F")
st.set_page_config(
    page_title="⚡ Enterprise Power Generation Corp — SUB_F", layout="wide")
st.header("⚡ Enterprise Power Generation Corp — SUB_F")

kpis = run_query("""
    select sum(amount_php) as billed_revenue, sum(usage_quantity) as total_kwh,
           avg(amount_php / nullif(usage_quantity,0)) as avg_rate_per_kwh,
           count(distinct billing_account_key) as active_accounts,
           avg(usage_quantity) as avg_kwh_per_account
    from marts.fct_recurring_billing
    where subsidiary_code = 'SUB_F' and date_trunc('month', billing_period) = date_trunc('month', current_date())
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Billed Revenue (MTD)", f"₱{kpis['billed_revenue'][0]:,.0f}")
c2.metric("Total kWh Consumed", f"{kpis['total_kwh'][0]:,.0f}")
c3.metric("Avg Rate / kWh", f"₱{kpis['avg_rate_per_kwh'][0]:.2f}")
c4.metric("Active Accounts", f"{kpis['active_accounts'][0]:,.0f}")
c5.metric("Avg kWh / Account", f"{kpis['avg_kwh_per_account'][0]:,.1f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Monthly kWh Consumption Trend")
    trend = run_query("""
        select billing_period, sum(usage_quantity) as kwh from marts.fct_recurring_billing
        where subsidiary_code = 'SUB_F' group by 1 order by 1
    """)
    st.plotly_chart(px.line(trend, x="billing_period",
                    y="kwh"), use_container_width=True)
with right:
    section_header("Revenue by Rate Class")
    by_rate = run_query("""
        select plan_class as rate_class, sum(amount_php) as revenue
        from marts.fct_recurring_billing where subsidiary_code = 'SUB_F' group by 1
    """)
    st.plotly_chart(px.pie(by_rate, names="rate_class",
                    values="revenue", hole=0.4), use_container_width=True)

section_header("Predicted Churn Risk (avg score, active accounts)")
churn = run_query("""
    select avg(score) as avg_churn_risk from ml.ml_scores where model_name = 'utility_churn_sub_f'
""")
st.metric("Avg Predicted Churn Risk", f"{churn['avg_churn_risk'][0]:.1%}")

section_header("Flagged Billing Anomalies",
               "From the utility anomaly detection notebook (§11e of the DS Blueprint)")
anomalies = run_query("""
    select b.billing_account_key, b.billing_period, b.usage_quantity, b.amount_php
    from marts.fct_recurring_billing b
    join ml.ml_scores s on s.entity_key = b.billing_account_key and s.model_name = 'billing_anomaly_sub_f'
    where b.subsidiary_code = 'SUB_F' and s.score = 1
    order by b.billing_period desc limit 20
""")
st.dataframe(anomalies, use_container_width=True)
download_csv_button(anomalies, "sub_f_flagged_anomalies.csv")

section_header("Billing Drill-Down")
drill = run_query("""
    select * from marts.fct_recurring_billing where subsidiary_code = 'SUB_F'
    order by billing_period desc limit 1000
""")
st.dataframe(drill, use_container_width=True)
download_csv_button(drill, "sub_f_energy_billing_detail.csv")
