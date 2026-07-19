import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_billing_anomalies(billing_df: pd.DataFrame, contamination: float = 0.02):
    features = billing_df[["usage_quantity", "amount_php"]].fillna(0)
    model = IsolationForest(contamination=contamination, random_state=42)
    billing_df = billing_df.copy()
    # 1 = anomaly, -1 -> 1 flip for readability
    billing_df["anomaly_score"] = -model.fit_predict(features)
    billing_df["is_anomaly"] = (billing_df["anomaly_score"] == 1).astype(int)
    return model, billing_df
