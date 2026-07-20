import streamlit as st
import plotly.express as px
import pandas as pd
from src.db import run_query
from src.queries import Q_GROUP_TREEMAP
from src.components import section_header, download_csv_button


st.set_page_config(
    page_title="📊 Group Overview — All Sector Clusters", layout="wide")

st.header("📊 Group Overview — All Sector Clusters")

df = run_query(Q_GROUP_TREEMAP)
numeric_cols = ["revenue_php", "customers"]
df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")

tab1, tab2, tab3 = st.tabs(["Treemap", "Sector Comparison", "Full Table"])

with tab1:
    fig = px.treemap(df, path=["sector_cluster", "subsidiary_name"], values="revenue_php",
                     title="Group Revenue Composition (Treemap by Sector → Subsidiary)")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    section_header("Revenue vs. Customer Count by Subsidiary")
    fig2 = px.scatter(df, x="customers", y="revenue_php", size="revenue_php", color="sector_cluster",
                      text="subsidiary_code", title="Revenue vs. Customer Base (bubble size = revenue)")
    fig2.update_traces(textposition="top center")
    st.plotly_chart(fig2, use_container_width=True)

    section_header("Revenue Share by Sector")
    sector_share = df.groupby("sector_cluster")[
        "revenue_php"].sum().reset_index()
    st.plotly_chart(px.pie(sector_share, names="sector_cluster", values="revenue_php", hole=0.4),
                    use_container_width=True)

with tab3:
    section_header("Full Detail")
    st.dataframe(df.sort_values("revenue_php", ascending=False),
                 use_container_width=True)
    download_csv_button(df, "group_overview.csv")

# --- Cross-sector customer overlap (customers engaged with 2+ subsidiaries) ---
st.divider()
section_header("Cross-Sector Customer Overlap", "Customers genuinely active in 2+ subsidiaries — cross-sell targets. Built on fct_customer_360 (Data Engineering (dbt) Blueprint §3.9), keyed on customer_identity_key — a real cross-subsidiary person match via email, not the subsidiary-scoped customer_key this table used to (incorrectly) group by.")
overlap_df = run_query("""
    select customer_identity_key, sectors_engaged, lifetime_value_php, engagement_span_days
    from marts.fct_customer_360
    where sectors_engaged > 1
    order by lifetime_value_php desc
    limit 200
""")
st.dataframe(overlap_df, use_container_width=True)
download_csv_button(overlap_df, "cross_sector_overlap.csv")

st.divider()
section_header("Customer 360 Lookup",
               "Full cross-subsidiary profile for one resolved identity")
identity_lookup = st.text_input("Enter a customer_identity_key")
if identity_lookup:
    profile = run_query(f"""
        select * from marts.fct_customer_360 where customer_identity_key = '{identity_lookup}'
    """)
    if len(profile) == 0:
        st.warning("No customer found with that identity key.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Sectors Engaged", f"{profile['sectors_engaged'][0]}")
        c2.metric("Lifetime Value",
                  f"₱{profile['lifetime_value_php'][0]:,.0f}")
        c3.metric("Engagement Span",
                  f"{profile['engagement_span_days'][0]} days")
        st.dataframe(profile, use_container_width=True)
