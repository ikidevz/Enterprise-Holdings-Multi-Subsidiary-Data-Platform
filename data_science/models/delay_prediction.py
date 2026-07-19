from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error


def train_delay_model(shipments_df):
    feature_cols = ["weight_kg", "volume_cbm",
                    "freight_revenue", "fuel_surcharge"]
    X, y = shipments_df[feature_cols], shipments_df["delay_days"]

    model = Ridge(alpha=1.0)
    model.fit(X, y)
    mae = mean_absolute_error(y, model.predict(X))
    return model, {"mae": mae}
