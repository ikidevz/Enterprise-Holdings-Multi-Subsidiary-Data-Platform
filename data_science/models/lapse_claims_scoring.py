import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report


def train_lapse_model(policies_df: pd.DataFrame):
    """
    Train policy lapse prediction model.

    Target:
        1 = LAPSED
        0 = ACTIVE

    Excludes:
        CANCELLED policies because cancellation behavior
        is different from lapse behavior.
    """

    df = policies_df.copy()

    # ------------------------------------
    # Normalize policy status
    # ------------------------------------
    df["policy_status"] = (
        df["policy_status"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    # ------------------------------------
    # Keep only active vs lapsed
    # ------------------------------------
    df = df[
        df["policy_status"].isin(
            ["ACTIVE", "LAPSED"]
        )
    ].copy()

    # ------------------------------------
    # Create target
    # ------------------------------------
    df["is_lapsed"] = (
        df["policy_status"] == "LAPSED"
    ).astype(int)

    # ------------------------------------
    # Feature engineering
    # ------------------------------------
    df["claims_ratio"] = (
        df["claims_ytd_php"] /
        df["premium_php"].replace(0, 1)
    )

    # optional: cap extreme ratios
    df["claims_ratio"] = (
        df["claims_ratio"]
        .clip(lower=0, upper=10)
    )

    # ------------------------------------
    # Validate target
    # ------------------------------------
    target_distribution = (
        df["is_lapsed"]
        .value_counts()
        .to_dict()
    )

    print(
        "Target distribution:",
        target_distribution
    )

    if df["is_lapsed"].nunique() < 2:
        raise ValueError(
            "Lapse model requires both ACTIVE and LAPSED policies."
        )

    # ------------------------------------
    # Categorical encoding
    # ------------------------------------
    occupation_dummies = pd.get_dummies(
        df["occupation"].fillna("unknown"),
        prefix="occupation",
        dtype=int
    )

    product_dummies = pd.get_dummies(
        df["product_line"].fillna("unknown"),
        prefix="product",
        dtype=int
    )

    # ------------------------------------
    # Numeric features
    # ------------------------------------
    numeric_cols = [
        "sum_insured_php",
        "premium_php",
        "claims_ratio"
    ]

    X_numeric = (
        df[numeric_cols]
        .fillna(0)
    )

    # Combine features
    X = pd.concat(
        [
            X_numeric,
            occupation_dummies,
            product_dummies
        ],
        axis=1
    )

    y = df["is_lapsed"]

    # ------------------------------------
    # Train/Test split
    # ------------------------------------
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # ------------------------------------
    # Model
    # ------------------------------------
    model = LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    )

    model.fit(
        X_train,
        y_train
    )

    # ------------------------------------
    # Evaluation
    # ------------------------------------
    preds = model.predict_proba(
        X_test
    )[:, 1]

    auc = roc_auc_score(
        y_test,
        preds
    )

    report = classification_report(
        y_test,
        model.predict(X_test),
        output_dict=True
    )

    metrics = {
        "auc": auc,
        "classification_report": report,
        "training_rows": len(df),
        "features": len(X.columns),
        "target_distribution": target_distribution
    }

    return (
        model,
        X.columns.tolist(),
        metrics
    )


def claims_ratio_summary(policies_df: pd.DataFrame) -> pd.DataFrame:
    policies_df = policies_df.copy()
    policies_df["claims_ratio"] = policies_df["claims_ytd_php"] / \
        policies_df["premium_php"].replace(0, 1)
    return policies_df.groupby("product_line")["claims_ratio"].mean().reset_index()
