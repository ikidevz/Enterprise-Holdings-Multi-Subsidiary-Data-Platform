import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score


def build_renewal_labels(leases_df: pd.DataFrame) -> pd.DataFrame:
    """
    One row per tenant, keyed on customer_key (not raw tenant_id) so the
    output joins cleanly back to marts.dim_customer — tenant_id itself is
    only ever exposed in the staging layer, and Streamlit/consumers should
    never need to reach past marts to use this score.
    """
    lease_counts = leases_df.groupby(
        "customer_key").size().rename("lease_count")
    latest_lease = (
        leases_df.sort_values("start_date")
        .groupby("customer_key").last()
        .join(lease_counts)
        .reset_index()
    )
    latest_lease["is_renewer"] = (latest_lease["lease_count"] > 1).astype(int)
    return latest_lease


def train_renewal_model(tenant_leases_df: pd.DataFrame):
    if tenant_leases_df["is_renewer"].nunique() < 2:
        raise ValueError(
            "is_renewer has only one class present — the lease_count > 1 label "
            "isn't discriminating in this run. Check the tenant/lease ratio in "
            "generate_sub_e.py (N_LEASES vs N_TENANTS), or regenerate the data "
            "with a fresh random draw before retraining."
        )

    business_type_dummies = pd.get_dummies(
        tenant_leases_df["business_type"].fillna("unknown"), prefix="biztype")
    numeric_cols = ["term_years", "monthly_rent_php",
                    "rent_escalation_pct", "area_sqm"]
    X = pd.concat([tenant_leases_df[numeric_cols].fillna(0),
                  business_type_dummies], axis=1)
    y = tenant_leases_df["is_renewer"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)
    preds = model.predict_proba(X_test)[:, 1]
    return model, X.columns.tolist(), {"auc": roc_auc_score(y_test, preds)}
