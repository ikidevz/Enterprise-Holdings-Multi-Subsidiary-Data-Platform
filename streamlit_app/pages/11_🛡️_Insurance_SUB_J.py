import streamlit as st
import plotly.express as px
from src.db import run_query
from src.auth import require_subsidiary_access
from src.components import section_header, download_csv_button

require_subsidiary_access("SUB_J")
st.set_page_config(
    page_title="🛡️ Enterprise Life & General Insurance — SUB_J", layout="wide")
st.header("🛡️ Enterprise Life & General Insurance — SUB_J")

kpis = run_query("""
    select sum(premium_php) as premium_written, sum(claims_ytd_php) as claims_ytd,
           avg(claims_ytd_php / nullif(premium_php,0)) as avg_claims_ratio,
           count(distinct policy_id) as active_policies,
           sum(case when policy_status = 'lapsed' then 1 else 0 end) * 100.0 / count(*) as lapse_pct
    from marts.fct_insurance_policies
""")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Premium Written", f"₱{kpis['premium_written'][0]:,.0f}")
c2.metric("Claims YTD", f"₱{kpis['claims_ytd'][0]:,.0f}")
c3.metric("Avg Claims Ratio", f"{kpis['avg_claims_ratio'][0]:.1%}")
c4.metric("Active Policies", f"{kpis['active_policies'][0]:,.0f}")
c5.metric("Lapse Rate", f"{kpis['lapse_pct'][0]:.1f}%")

st.divider()
left, right = st.columns(2)
with left:
    section_header("Claims Ratio by Product Line")
    by_product = run_query("""
        select product_line, avg(claims_ytd_php / nullif(premium_php,0)) as claims_ratio
        from marts.fct_insurance_policies group by 1
    """)
    st.plotly_chart(px.bar(by_product, x="product_line", y="claims_ratio",
                    color="product_line"), use_container_width=True)
with right:
    section_header("Premium Mix by Product Line")
    by_premium = run_query(
        "select product_line, sum(premium_php) as premium from marts.fct_insurance_policies group by 1")
    st.plotly_chart(px.pie(by_premium, names="product_line",
                    values="premium", hole=0.4), use_container_width=True)

section_header("Top 20 Highest Lapse-Risk Policies")
top_lapse = run_query("""
    select p.policy_id, p.product_line, p.premium_php, p.policy_status, c.occupation, s.score
    from marts.fct_insurance_policies p
    join marts.dim_customer c on c.customer_key = p.customer_key
    join ml.ml_scores s on s.entity_key = p.policy_id and s.model_name = 'insurance_lapse'
    order by s.score desc limit 20
""")
st.dataframe(top_lapse, use_container_width=True)
download_csv_button(top_lapse, "sub_j_top_lapse_risk.csv")

section_header("Premium Written by Policyholder Occupation",
               "Resolvable now that fct_insurance_policies carries a real customer_key")
by_occupation = run_query("""
    select c.occupation, sum(p.premium_php) as premium
    from marts.fct_insurance_policies p
    join marts.dim_customer c on c.customer_key = p.customer_key
    group by 1 order by 2 desc
""")
st.plotly_chart(px.bar(by_occupation, x="occupation", y="premium",
                color="occupation"), use_container_width=True)
