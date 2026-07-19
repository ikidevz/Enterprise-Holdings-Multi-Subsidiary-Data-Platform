from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import pandas as pd


def build_customer_segments(rfm_df: pd.DataFrame, n_clusters: int = 4):
    features = rfm_df[["frequency", "monetary_total", "recency_days"]]
    scaled = StandardScaler().fit_transform(features)

    model = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    rfm_df = rfm_df.copy()
    rfm_df["segment_id"] = model.fit_predict(scaled)

    profile = (
        rfm_df.groupby("segment_id")[
            ["frequency", "monetary_total", "recency_days"]]
        .mean().rename(columns=lambda c: f"avg_{c}").reset_index()
    )
    return rfm_df, profile
