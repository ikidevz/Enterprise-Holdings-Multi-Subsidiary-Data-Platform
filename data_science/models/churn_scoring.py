import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score


def build_churn_features(billing_df: pd.DataFrame, accounts_df: pd.DataFrame,
                         churn_window_days: int = 60) -> pd.DataFrame:
    """
    billing_df: rows from fct_recurring_billing, one per (billing_account_key, billing_period).
    accounts_df: dim_billing_account rows (account_name, region, plan_class).

    churn_window_days: an account is labeled churned if its last billing record is
    more than this many days older than the dataset's latest period — a real recency
    cutoff, not a tie against the single most-recent date in the whole dataset.
    Comparing against the exact global max (the previous version) meant only the one
    account that happened to tie that date could ever be labeled "not churned,"
    collapsing the label to a single class almost every run.
    """
    billing_df = billing_df.sort_values(
        ["billing_account_key", "billing_period"])
    billing_df["usage_pct_change"] = (
        billing_df.groupby("billing_account_key")[
            "usage_quantity"].pct_change()
    )
    latest_period = billing_df["billing_period"].max()
    cutoff = latest_period - pd.Timedelta(days=churn_window_days)

    last_seen = billing_df.groupby("billing_account_key")[
        "billing_period"].max()
    churn_label = (last_seen < cutoff).astype(int).rename("is_churned")

    features = (
        billing_df.groupby("billing_account_key")
        .agg(avg_usage=("usage_quantity", "mean"),
             usage_trend=("usage_pct_change", "mean"),
             avg_amount=("amount_php", "mean"))
        .join(churn_label)
        .reset_index()
        .merge(accounts_df[["billing_account_key", "plan_class"]], on="billing_account_key", how="left")
    )
    return features


def train_churn_model(features_df: pd.DataFrame):
    if features_df["is_churned"].nunique() < 2:
        raise ValueError(
            "is_churned has only one class present — try widening or narrowing "
            "churn_window_days in build_churn_features() so the recency cutoff "
            "actually splits the account population into both classes."
        )

    plan_dummies = pd.get_dummies(
        features_df["plan_class"].fillna("unknown"), prefix="plan")
    X = pd.concat([features_df[["avg_usage", "usage_trend",
                  "avg_amount"]].fillna(0), plan_dummies], axis=1)
    y = features_df["is_churned"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = RandomForestClassifier(random_state=42, n_estimators=200)
    model.fit(X_train, y_train)
    preds = model.predict_proba(X_test)[:, 1]
    return model, X.columns.tolist(), {"auc": roc_auc_score(y_test, preds)}
