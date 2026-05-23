import numpy as np
import pandas as pd

from datetime import timedelta

from app.ml.constants import FEATURES


def generate_future_features(
    df: pd.DataFrame,
    model,
    days_ahead: int
) -> tuple:
    """
    Iterative multi-step forecasting.

    Each future day's lag1 uses the predicted value from the previous step,
    lag7 uses 7 steps back (mix of actuals and predictions),
    rolling_mean_7 updates with each new prediction.

    For Random Forest, also returns per-tree 5th/95th percentile bounds
    (confidence interval). For other models, lower/upper are None.
    """

    last_date = df["date"].max()
    revenue_history = list(df["revenue"].values)
    day_number_base = int(df["day_number"].max())
    predicted_values: list[float] = []

    future_dates = pd.date_range(
        start=last_date + timedelta(days=1),
        periods=days_ahead
    )

    # Detect Random Forest — only sklearn ensemble with estimators_ supports CI
    inner_model = (
        model.named_steps.get("model")
        if hasattr(model, "named_steps")
        else model
    )
    has_ci = hasattr(inner_model, "estimators_")

    lower_bounds: list[float] | None = [] if has_ci else None
    upper_bounds: list[float] | None = [] if has_ci else None

    for i in range(1, days_ahead + 1):

        future_date = last_date + timedelta(days=i)
        dow = future_date.weekday()

        lag1 = (
            predicted_values[-1]
            if predicted_values
            else revenue_history[-1]
        )

        combined = revenue_history + predicted_values

        def _lag(n: int) -> float:
            """Lag-n value from combined history."""
            idx = len(combined) - n
            return float(combined[idx]) if idx >= 0 else float(combined[0])

        lag7   = _lag(7)
        lag14  = _lag(14)
        lag21  = _lag(21)
        lag30  = _lag(30)
        lag182 = _lag(182)
        lag364 = _lag(364)

        recent_7  = combined[-7:]
        recent_14 = combined[-14:]
        recent_30 = combined[-30:]
        rolling_mean_7  = float(np.mean(recent_7))
        rolling_std_7   = float(np.std(recent_7)) if len(recent_7) > 1 else 0.0
        rolling_mean_14 = float(np.mean(recent_14))
        rolling_mean_30 = float(np.mean(recent_30))

        row = {
            "day_number":      day_number_base + i,
            "day_of_week":     dow,
            "month":           future_date.month,
            "week_of_year":    int(future_date.isocalendar().week),
            "weekend":         int(dow >= 5),
            "lag1":            lag1,
            "lag7":            lag7,
            "lag14":           lag14,
            "lag21":           lag21,
            # Сезонные лаги: берутся из реальной истории (revenue_history).
            # _lag(n) корректно индексирует combined = history + predicted,
            # поэтому lag364 для дня i даёт выручку ровно (364-i+1) дней назад.
            # Если истории меньше n дней — возвращается самое раннее значение.
            "lag30":           lag30,
            "lag182":          lag182,
            "lag364":          lag364,
            "rolling_mean_7":  rolling_mean_7,
            "rolling_std_7":   rolling_std_7,
            "rolling_mean_14": rolling_mean_14,
            "rolling_mean_30": rolling_mean_30,
            "month_start":     int(future_date.day <= 5),
            "month_end":       int(future_date.day >= 25),
            # Будущих событий не планируем — is_event=0.
            # Это ключевое: модель не перенесёт прошлый всплеск на будущие даты.
            "is_event":        0,
        }

        for j in range(7):
            row[f"dow_{j}"] = 1 if j == dow else 0

        X_step = pd.DataFrame([row])[FEATURES]

        if X_step.isnull().any().any():
            raise ValueError(
                f"Future features contain NaN at step {i}"
            )

        pred = float(model.predict(X_step)[0])
        pred = max(pred, 0.0)
        predicted_values.append(pred)

        # --- CONFIDENCE INTERVAL (Random Forest only) ---
        if has_ci:
            # .values — numpy array без имён признаков, подавляет UserWarning sklearn
            X_arr = X_step.values
            tree_preds = np.array([
                tree.predict(X_arr)[0]
                for tree in inner_model.estimators_
            ])
            lower_bounds.append(max(0.0, float(np.percentile(tree_preds, 5))))
            upper_bounds.append(float(np.percentile(tree_preds, 95)))

    return future_dates, None, predicted_values, lower_bounds, upper_bounds
