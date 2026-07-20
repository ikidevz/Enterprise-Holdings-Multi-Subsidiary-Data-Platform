import streamlit as st
import pandas as pd
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_C")
st.set_page_config(
    page_title="🏦 Enterprise Bank & Trust Corp — SUB_C", layout="wide")
st.header("🏦 Enterprise Bank & Trust Corp — SUB_C")

kpis = run_query("""
    select sum(outstanding_balance) as outstanding, avg(interest_rate) as avg_rate,
           sum(case when days_past_due > 30 then 1 else 0 end) * 100.0 / count(*) as delinquency_pct,
           sum(principal_amount) as total_originated,
           count(distinct loan_business_key) as loan_count
    from marts.fct_loans
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Outstanding Portfolio", f"₱{kpis['outstanding'][0]:,.0f}")
c2.metric("Avg Interest Rate", f"{kpis['avg_rate'][0]:.2f}%")
c3.metric("Delinquency Rate (>30d)", f"{kpis['delinquency_pct'][0]:.1f}%")
c4.metric("Total Originated", f"₱{kpis['total_originated'][0]:,.0f}")
c5.metric("Loan Count", f"{kpis['loan_count'][0]:,.0f}")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Portfolio Mix by Loan Type")
    by_type = run_query("""
        select loan_type, sum(outstanding_balance) as outstanding from marts.fct_loans group by 1
    """)
    st.plotly_chart(px.pie(by_type, names="loan_type",
                    values="outstanding", hole=0.4), use_container_width=True)
with right:
    section_header("Predicted Risk Score Distribution")
    risk = run_query("""
        select score from ml.ml_scores where model_name = 'loan_risk'
    """)
    st.plotly_chart(px.histogram(risk, x="score", nbins=20),
                    use_container_width=True)

section_header("Top 20 Highest-Risk Loans")
top_risk = run_query("""
    select l.loan_business_key, l.loan_type, l.outstanding_balance, l.days_past_due,
           c.credit_score, c.employment_type, s.score
    from marts.fct_loans l
    join marts.dim_customer c on c.customer_key = l.customer_key
    join ml.ml_scores s on s.entity_key = l.loan_business_key and s.model_name = 'loan_risk'
    order by s.score desc limit 20
""")
st.dataframe(top_risk, use_container_width=True)
download_csv_button(top_risk, "sub_c_top_risk_loans.csv")

section_header("Borrower Credit Score Distribution",
               "Resolvable now that fct_loans carries a real customer_key")
credit_dist = run_query("""
    select c.credit_score
    from marts.fct_loans l
    join marts.dim_customer c on c.customer_key = l.customer_key
""")
st.plotly_chart(px.histogram(credit_dist, x="credit_score",
                nbins=25), use_container_width=True)

section_header("Accounts Receivable Aging",
               "From fct_ar_aging_snapshot (Data Engineering (dbt) Blueprint §3.9) — point-in-time as of the last dbt run")
aging = run_query("""
    select aging_bucket, sum(outstanding_balance) as total_outstanding, count(*) as loan_count
    from marts.fct_ar_aging_snapshot
    group by 1
""")
bucket_order = ["current", "1-30_days",
                "31-60_days", "61-90_days", "90_plus_days"]
aging["aging_bucket"] = pd.Categorical(
    aging["aging_bucket"], categories=bucket_order, ordered=True)
aging = aging.sort_values("aging_bucket")
st.plotly_chart(px.bar(aging, x="aging_bucket", y="total_outstanding",
                color="aging_bucket"), use_container_width=True)
st.dataframe(aging, use_container_width=True)
