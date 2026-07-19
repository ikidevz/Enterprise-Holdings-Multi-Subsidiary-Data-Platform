import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


def segment_by_clv(customer_360_df: pd.DataFrame, n_clusters: int = 4):
    features = customer_360_df[[
        "sectors_engaged", "lifetime_value_php", "engagement_span_days"]].fillna(0)
    scaled = StandardScaler().fit_transform(features)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    customer_360_df = customer_360_df.copy()
    customer_360_df["clv_segment"] = model.fit_predict(scaled)

    profile = (
        customer_360_df.groupby("clv_segment")[
            ["sectors_engaged", "lifetime_value_php", "engagement_span_days"]]
        .mean().reset_index()
    )
    return customer_360_df, profile
