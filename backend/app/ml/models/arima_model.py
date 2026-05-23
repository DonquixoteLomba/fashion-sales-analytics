import warnings
import numpy as np
import pandas as pd

from statsmodels.tsa.statespace.sarimax import SARIMAX

from app.ml.metrics import calculate_mae, calculate_mape, calculate_rmse
from app.ml.comparison import build_comparison

# SARIMA(1,1,1)(1,0,1,7):
#   (1,1,1)  — несезонная часть: AR(1), дифференцирование d=1, MA(1)
#   (1,0,1,7)— сезонная часть: сезонный AR(1) и MA(1), период s=7 (неделя)
# Если в данных есть события, используется SARIMAX с внешним регрессором
# is_event (0/1). При прогнозировании будущего exog=0 — модель не переносит
# прошлый всплеск на будущие даты.

SARIMA_ORDER    = (1, 1, 1)
SARIMA_SEASONAL = (1, 0, 1, 7)
MIN_POINTS_SARIMA = 21


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------

def _build_exog(index: pd.DatetimeIndex, event_dates: set[str]) -> np.ndarray:
    """Вектор-столбец is_event по датам временного ряда."""
    arr = np.array(
        [1 if str(d.date()) in event_dates else 0 for d in index],
        dtype=float,
    ).reshape(-1, 1)
    return arr


def _fit_model(
    values: np.ndarray,
    exog: np.ndarray | None = None,
    use_sarima: bool = True,
):
    """
    Обучает SARIMAX(1,1,1)(1,0,1,7) или ARIMA(1,1,1) (fallback).
    exog=None — события не передаются (нет событий в данных).
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")

        seasonal = SARIMA_SEASONAL if (use_sarima and len(values) >= MIN_POINTS_SARIMA) \
                   else (0, 0, 0, 0)

        model = SARIMAX(
            values.astype(float),
            exog=exog,
            order=SARIMA_ORDER,
            seasonal_order=seasonal,
            enforce_stationarity=False,
            enforce_invertibility=False,
        )
        return model.fit(disp=False)


# ---------------------------------------------------------------------------
# Оценка качества
# ---------------------------------------------------------------------------

def evaluate_arima(
    series: pd.Series,
    test_size: int,
    event_dates: set[str] | None = None,
) -> tuple[float, float, float]:
    """
    Оценивает SARIMA на отложенной выборке (последние test_size точек).
    Возвращает (mae, mape, rmse).
    """
    event_dates = event_dates or set()

    train_vals = series.iloc[:-test_size].values
    test_vals  = series.iloc[-test_size:].values

    # Внешний регрессор — только если в данных есть хотя бы одно событие
    has_datetime_index = isinstance(series.index, pd.DatetimeIndex)
    use_exog = bool(event_dates) and has_datetime_index

    if use_exog:
        full_exog  = _build_exog(series.index, event_dates)
        train_exog = full_exog[:-test_size]
        test_exog  = full_exog[-test_size:]
    else:
        train_exog = test_exog = None

    fitted   = _fit_model(train_vals, exog=train_exog)
    forecast = np.maximum(
        fitted.forecast(steps=test_size, exog=test_exog), 0.0
    )

    return (
        float(calculate_mae(test_vals, forecast)),
        float(calculate_mape(test_vals, forecast)),
        float(calculate_rmse(test_vals, forecast)),
    )


# ---------------------------------------------------------------------------
# Полный пайплайн прогнозирования
# ---------------------------------------------------------------------------

def run_arima_pipeline(
    series: pd.Series,
    days_ahead: int,
    event_dates: set[str] | None = None,
) -> tuple:
    """
    Полный SARIMA-пайплайн — возвращает ту же 5-кортежную структуру,
    что и train_and_forecast для sklearn-моделей:
    (forecast_list, mae, mape, rmse, comparison_list)

    series: pd.Series с DatetimeIndex и дневной выручкой.
    event_dates: множество дат событий 'YYYY-MM-DD'.
    """
    event_dates = event_dates or set()
    n = len(series)
    split_idx = int(n * 0.8)
    test_size = n - split_idx

    if test_size < 1:
        raise ValueError("Недостаточно данных для оценки модели")

    # Внешний регрессор — только если есть хотя бы одно событие в данных
    has_events = bool(event_dates) and any(
        str(d.date()) in event_dates for d in series.index
    )

    if has_events:
        full_exog  = _build_exog(series.index, event_dates)
        train_exog = full_exog[:split_idx]
        test_exog  = full_exog[split_idx:]
        final_exog = full_exog
        future_exog = np.zeros((days_ahead, 1))  # будущих событий нет
    else:
        train_exog = test_exog = final_exog = future_exog = None

    # --- МЕТРИКИ (train → test) ---
    mae, mape, rmse = evaluate_arima(series, test_size, event_dates)

    # --- СРАВНИТЕЛЬНЫЙ ГРАФИК ---
    fitted_eval = _fit_model(series.iloc[:split_idx].values, exog=train_exog)
    fitted_vals = fitted_eval.fittedvalues
    train_actual = series.iloc[:split_idx].values
    train_pred   = np.where(np.isnan(fitted_vals), train_actual, fitted_vals)
    train_pred   = np.maximum(train_pred, 0.0)

    test_pred  = np.maximum(
        fitted_eval.forecast(steps=test_size, exog=test_exog), 0.0
    )
    full_pred  = np.concatenate([train_pred, test_pred])

    comparison = build_comparison(
        dates=series.index,
        actual=series.values,
        predicted=full_pred,
    )

    # --- ПРОГНОЗ НА БУДУЩЕЕ ---
    fitted_final = _fit_model(series.values, exog=final_exog)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        forecast_result = fitted_final.get_forecast(
            steps=days_ahead,
            exog=future_exog,
        )

    point    = np.maximum(forecast_result.predicted_mean, 0.0)
    conf     = forecast_result.conf_int(alpha=0.10)   # 90% CI
    conf_arr = np.asarray(conf)
    lower    = np.maximum(conf_arr[:, 0], 0.0)
    upper    = conf_arr[:, 1]

    last_date    = series.index[-1]
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=days_ahead,
        freq="D",
    )

    forecast = [
        {
            "date":               str(d.date()),
            "predicted_revenue":  float(p),
            "lower":              float(l),
            "upper":              float(u),
        }
        for d, p, l, u in zip(future_dates, point, lower, upper)
    ]

    return forecast, mae, mape, rmse, comparison
