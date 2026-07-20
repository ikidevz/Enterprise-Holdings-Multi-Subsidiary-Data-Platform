import streamlit as st
import plotly.express as px
from src.db import run_query
from src.components import section_header, download_csv_button

st.set_page_config(
    page_title="🤖 Data Science Insights", layout="wide")
st.header("🤖 Data Science Insights")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Customer Segmentation", "Cross-Sector Bundles", "Risk & Forecast Scores",
     "Model Coverage", "Next-Best-Offer", "Anomaly Detection"]
)

with tab1:
    section_header("Segment Sizes and Value")
    seg = run_query("""
        select "segment_id", count(*) as customers, avg("monetary_total") as avg_value,
               avg("frequency") as avg_frequency, avg("recency_days") as avg_recency
        from ml.customer_segments group by 1 order by 1
    """)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(px.bar(seg, x="segment_id", y="customers",
                        color="segment_id"), use_container_width=True)
    with right:
        st.plotly_chart(px.scatter(seg, x="avg_recency", y="avg_value", size="customers", color="segment_id",
                                   text="segment_id"), use_container_width=True)
    st.dataframe(seg, use_container_width=True)
    download_csv_button(seg, "customer_segments_summary.csv")

with tab2:
    section_header("Top Cross-Sector Association Rules")
    rules = run_query("""
        select * from ml.association_rules order by "lift" desc limit 30
    """)
    st.plotly_chart(px.bar(rules.head(15), x="lift", y="antecedents", orientation="h",
                           hover_data=["consequents", "confidence"]), use_container_width=True)
    st.dataframe(rules, use_container_width=True)
    download_csv_button(rules, "association_rules.csv")

with tab3:
    section_header("Average Score by Subsidiary and Model")
    scores = run_query(
        'select "ENTITY_KEY",model_name, avg(score) as avg_score from ml.ml_scores group by 1,2 LIMIT 1000')
    st.plotly_chart(px.bar(scores, x="entity_key", y="avg_score", color="model_name", barmode="group"),
                    use_container_width=True)

    section_header("Score Distribution by Model")
    model_choice = st.selectbox("Select model", scores["model_name"].unique())
    dist = run_query(
        f"select score from ml.ml_scores where model_name = '{model_choice}'")
    st.plotly_chart(px.histogram(dist, x="score", nbins=25),
                    use_container_width=True)

with tab4:
    section_header("Model Run Coverage",
                   "How recently each model last scored, and how many entities")
    coverage = run_query("""
        select model_name, count(distinct entity_key) as entities_scored, max(scored_at) as last_scored
        from ml.ml_scores group by 1 order by 2 desc
    """)
    st.dataframe(coverage, use_container_width=True)
    download_csv_button(coverage, "model_coverage.csv")

with tab5:
    section_header("Next-Best-Offer Recommendations",
                   "Item-based collaborative filtering over the cross-sector engagement matrix (§11d of the DS Blueprint)")
    recs = run_query("""
        select "recommended_subsidiary", count(*) as customers_targeted
        from ml.customer_recommendations
        group by 1 order by 2 desc
    """)
    st.plotly_chart(px.bar(recs, x="recommended_subsidiary", y="customers_targeted", color="recommended_subsidiary"),
                    use_container_width=True)

    section_header("Look Up Recommendations for a Customer")
    customer_lookup = st.text_input("Enter a group_customer_key")
    if customer_lookup:
        lookup_result = run_query(f"""
            select recommended_subsidiary, rank from ml.customer_recommendations
            where group_customer_key = '{customer_lookup}' order by rank
        """)
        st.dataframe(lookup_result, use_container_width=True)

with tab6:
    section_header("Flagged Billing Anomalies Across All Utility Subsidiaries",
                   "From the anomaly detection notebook (§11e of the DS Blueprint)")
    anomaly_summary = run_query("""
        select "ENTITY_KEY", count(*) as flagged_count
        from ml.ml_scores
        where model_name like 'billing_anomaly_%' and score = 1
        group by 1
    """)
    st.plotly_chart(px.bar(anomaly_summary, x="entity_key", y="flagged_count", color="entity_key"),
                    use_container_width=True)
    st.dataframe(anomaly_summary, use_container_width=True)
