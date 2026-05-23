import pandas as pd
import numpy as np

from app.ml.features import (
    make_features
)

from app.ml.constants import (
    FEATURES
)

from app.ml.model_registry import (
    MODELS,
    get_model_by_name
)

from app.ml.future_generation import (
    generate_future_features
)

from app.ml.comparison import (
    build_comparison
)

from app.ml.metrics import (
    calculate_mae,
    calculate_mape,
    calculate_rmse,
)


def train_and_forecast(
    df: pd.DataFrame,
    days_ahead: int = 7,
    model_name: str = "ridge",
    event_dates: set[str] | None = None,
):

    df = df.copy()

    # --- VALIDATION ---

    _valid = set(MODELS.keys()) | {"arima"}
    if model_name not in _valid:

        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    if days_ahead <= 0:
        raise ValueError(
            "days_ahead must be > 0"
        )

    df = df.dropna(
        subset=["date", "revenue"]
    )

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["date"]
    )

    # Защита от будущих дат
    df = df[
        df["date"] <= pd.Timestamp.now()
    ]

    # --- AGGREGATION ---

    df["date"] = pd.to_datetime(
        df["date"]
    ).dt.date

    df = (
        df
        .groupby("date")
        .agg({"revenue": "sum"})
        .reset_index()
        .sort_values("date")
    )

    if len(df) < 10:

        raise ValueError(
            f"Too few data points: {len(df)}"
        )

    # --- ARIMA (отдельный путь, не требует feature engineering) ---

    if model_name == "arima":

        from app.ml.models.arima_model import run_arima_pipeline

        series = pd.Series(
            df["revenue"].astype(float).values,
            index=pd.to_datetime(df["date"]),
            name="revenue",
        )

        return run_arima_pipeline(series, days_ahead, event_dates or set())

    # --- FEATURE ENGINEERING ---

    df = make_features(df, event_dates=event_dates)

    df = df.dropna()

    if len(df) < 10:

        raise ValueError(
            "Not enough data after "
            "feature engineering"
        )

    # --- FEATURES / TARGET ---

    X = df[FEATURES]

    y = df["revenue"].astype(float)

    # --- TRAIN / TEST SPLIT ---

    split_index = int(len(df) * 0.8)

    X_train = X.iloc[:split_index]

    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]

    y_test = y.iloc[split_index:]

    if len(X_train) == 0 or len(X_test) == 0:

        raise ValueError(
            "Not enough data for train/test split"
        )

    # --- TRAIN ON TRAIN SET (for metrics) ---

    model_eval = get_model_by_name(model_name)

    model_eval.fit(X_train, y_train)

    y_pred_test = model_eval.predict(X_test)

    y_pred_test = np.maximum(y_pred_test, 0)

    # --- METRICS ---

    mae  = calculate_mae(y_test, y_pred_test)
    mape = calculate_mape(y_test, y_pred_test)
    rmse = calculate_rmse(y_test, y_pred_test)

    # --- FINAL MODEL (trained on all data) ---

    model_final = get_model_by_name(model_name)

    model_final.fit(X, y)

    # --- FULL PREDICTIONS (for comparison chart) ---

    full_pred = model_final.predict(X)

    full_pred = np.maximum(full_pred, 0)

    # --- ITERATIVE FUTURE FORECAST ---
    # generate_future_features обновляет lag1/lag7/rolling итеративно

    future_dates, _, predicted_values, lower_bounds, upper_bounds = (
        generate_future_features(
            df=df,
            model=model_final,
            days_ahead=days_ahead
        )
    )

    # --- FORECAST RESULT ---

    forecast = []
    for i, (date, pred) in enumerate(zip(future_dates, predicted_values)):
        item: dict = {
            "date": str(date.date()),
            "predicted_revenue": pred,
        }
        if lower_bounds is not None:
            item["lower"] = lower_bounds[i]
            item["upper"] = upper_bounds[i]
        forecast.append(item)

    # --- COMPARISON ---

    comparison = build_comparison(
        dates=df["date"],
        actual=y,
        predicted=full_pred
    )

    return (
        forecast,
        float(mae),
        float(mape),
        float(rmse),
        comparison,
    )
