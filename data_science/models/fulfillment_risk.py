import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score


def train_fulfillment_model(orders_df: pd.DataFrame):
    """
    orders_df includes dim_customer join (industry, credit_limit_php) —
    under-fulfillment risk correlates with customer industry and order size,
    not just order-level fields.
    """
    orders_df = orders_df.copy()
    orders_df["fulfillment_pct"] = (
        orders_df["delivered_qty"].astype(
            float) / orders_df["order_qty"].replace(0, 1)
    )
    orders_df["is_underfulfilled"] = (
        orders_df["fulfillment_pct"] < 0.85).astype(int)
    industry_dummies = pd.get_dummies(
        orders_df["industry"].fillna("unknown"), prefix="industry")

    numeric_cols = ["order_qty", "order_value_php", "credit_limit_php"]
    X = pd.concat([orders_df[numeric_cols].fillna(0),
                  industry_dummies], axis=1)
    y = orders_df["is_underfulfilled"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = RandomForestClassifier(random_state=42, n_estimators=200)
    model.fit(X_train, y_train)
    preds = model.predict_proba(X_test)[:, 1]
    return model, X.columns.tolist(), {"auc": roc_auc_score(y_test, preds)}
