import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score, classification_report
from sklearn.preprocessing import OneHotEncoder


def train_risk_model(loans_df: pd.DataFrame):
    """
    loans_df now includes borrower attributes (credit_score, employment_type) joined in
    from dim_customer via fct_loans.customer_key — previously this model only ever saw
    loan-level fields (term, principal, rate) with no signal about the borrower themselves,
    because fct_loans didn't carry a resolvable customer_key at all.
    """
    loans_df = loans_df.copy()
    loans_df["is_delinquent"] = (loans_df["days_past_due"] > 30).astype(int)
    loans_df["employment_type"] = loans_df["employment_type"].fillna("unknown")

    numeric_cols = ["term_months", "principal_amount", "interest_rate",
                    "outstanding_balance", "monthly_payment", "credit_score"]
    employment_dummies = pd.get_dummies(
        loans_df["employment_type"], prefix="employment")

    X = pd.concat([loans_df[numeric_cols].fillna(
        loans_df[numeric_cols].median()), employment_dummies], axis=1)
    y = loans_df["is_delinquent"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    model = GradientBoostingClassifier(random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict_proba(X_test)[:, 1]

    return model, X.columns.tolist(), {
        "auc": roc_auc_score(y_test, preds),
        "report": classification_report(y_test, model.predict(X_test)),
    }
