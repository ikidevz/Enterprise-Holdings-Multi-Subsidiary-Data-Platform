import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from prophet import Prophet


def forecast_retail_sales(
    sales_df: pd.DataFrame,
    periods: int = 30
):
    """
    Forecast retail sales using Prophet.

    Input:
        sales_df:
            order_date
            net_sales

    Output:
        model
        forecast dataframe
    """

    # ------------------------------------
    # Aggregate daily revenue
    # ------------------------------------
    daily = (
        sales_df
        .groupby(
            sales_df["order_date"].dt.date
        )["net_sales"]
        .sum()
        .reset_index()
    )

    daily.columns = [
        "ds",
        "y"
    ]

    daily["ds"] = pd.to_datetime(
        daily["ds"]
    )

    # ------------------------------------
    # Train Prophet
    # ------------------------------------
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False
    )

    model.fit(
        daily
    )

    # ------------------------------------
    # Create future dates
    # ------------------------------------
    future = model.make_future_dataframe(
        periods=periods,
        freq="D"
    )

    # ------------------------------------
    # Forecast
    # ------------------------------------
    forecast = model.predict(
        future
    )

    return model, forecast


def create_time_features(
    df: pd.DataFrame,
    date_col: str,
    target_col: str | None = None
):

    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    if target_col is None or target_col not in df.columns:

        daily = (
            df
            .groupby(date_col)
            .size()
            .rename("target")
        )

    else:

        daily = (
            df
            .groupby(date_col)[target_col]
            .sum()
            .rename("target")
        )

    daily = (
        daily
        .asfreq("D", fill_value=0)
        .reset_index()
    )

    daily["day_of_week"] = (
        daily[date_col]
        .dt.dayofweek
    )

    daily["day_of_month"] = (
        daily[date_col]
        .dt.day
    )

    daily["month"] = (
        daily[date_col]
        .dt.month
    )

    daily["lag_1"] = (
        daily["target"]
        .shift(1)
    )

    daily["lag_7"] = (
        daily["target"]
        .shift(7)
    )

    daily["lag_14"] = (
        daily["target"]
        .shift(14)
    )

    daily["lag_30"] = (
        daily["target"]
        .shift(30)
    )

    daily["rolling_7"] = (
        daily["target"]
        .shift(1)
        .rolling(7)
        .mean()
    )

    daily["rolling_30"] = (
        daily["target"]
        .shift(1)
        .rolling(30)
        .mean()
    )

    return daily.dropna()


def forecast_occupancy(
    bookings_df: pd.DataFrame,
    periods: int = 30
):

    data = create_time_features(
        bookings_df,
        date_col="checkin_date"
    )

    features = [
        "day_of_week",
        "day_of_month",
        "month",
        "lag_1",
        "lag_7",
        "lag_14",
        "lag_30",
        "rolling_7",
        "rolling_30"
    ]

    X = data[features]
    y = data["target"]

    model = RandomForestRegressor(
        n_estimators=300,
        random_state=42
    )

    model.fit(X, y)

    future = []

    history = data.copy()

    for _ in range(periods):

        next_date = (
            history["checkin_date"]
            .max()
            + pd.Timedelta(days=1)
        )

        row = {

            "day_of_week":
                next_date.dayofweek,

            "day_of_month":
                next_date.day,

            "month":
                next_date.month,


            "lag_1":
                history["target"].iloc[-1],

            "lag_7":
                history["target"].iloc[-7],

            "lag_14":
                history["target"].iloc[-14],

            "lag_30":
                history["target"].iloc[-30],


            "rolling_7":
                history["target"]
                .tail(7)
                .mean(),

            "rolling_30":
                history["target"]
                .tail(30)
                .mean()
        }

        pred = model.predict(
            pd.DataFrame([row])
        )[0]

        future.append(
            {
                "date": next_date,
                "forecast_bookings":
                    max(0, round(pred))
            }
        )

        history = pd.concat(
            [
                history,
                pd.DataFrame(
                    [{
                        "checkin_date": next_date,
                        "target": pred
                    }]
                )
            ],
            ignore_index=True
        )

    return model, pd.DataFrame(future)


def prepare_forecast_output(
    forecast_df: pd.DataFrame,
    subsidiary_code: str,
    metric_name: str
):

    output = forecast_df.copy()

    output = output.rename(
        columns={
            "date": "forecast_date",
            "forecast_bookings": "forecast_value"
        }
    )

    output["subsidiary_code"] = subsidiary_code
    output["metric_name"] = metric_name

    output["generated_at"] = pd.Timestamp.now()

    return output[
        [
            "forecast_date",
            "forecast_value",
            "subsidiary_code",
            "metric_name",
            "generated_at"
        ]
    ]
