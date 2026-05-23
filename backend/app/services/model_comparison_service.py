import logging
import pandas as pd

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.sale import Sale

from app.ml.features import (
    make_features
)

from app.ml.models.linear_model import (
    get_linear_model
)

from app.ml.models.ridge_model import (
    get_ridge_model
)

from app.ml.models.random_forest import (
    get_random_forest
)

from app.ml.models.xgboost_model import (
    get_xgboost_model
)

from app.ml.models.naive_model import (
    get_naive_model
)

from app.ml.evaluate import (
    evaluate_model
)

from app.ml.constants import FEATURES

from app.utils.data_preparation import (
    prepare_daily_sales_dataframe,
    load_event_dates,
)


logger = logging.getLogger(__name__)


# --- MODEL COMPARISON ---

def compare_models(
    db: Session
):

    try:

        sales = db.query(Sale).all()

        if not sales:

            raise ValueError(
                "No sales data available"
            )

        # --- PREPARE DATA ---

        daily = (
            prepare_daily_sales_dataframe(
                sales
            )
        )

        event_dates = load_event_dates(db)

        df = make_features(daily, event_dates=event_dates)

        df = df.dropna()

        if len(df) < 10:

            raise ValueError(
                "Not enough data for model comparison"
            )

        # --- FEATURES ---

        X = df[FEATURES]

        y = df["revenue"]

        split_index = int(
            len(df) * 0.8
        )

        X_train = X[:split_index]

        X_test = X[split_index:]

        y_train = y[:split_index]

        y_test = y[split_index:]

        # --- MODELS ---

        models = {
            "naive":              get_naive_model(),
            "linear_regression":  get_linear_model(),
            "ridge":              get_ridge_model(),
            "random_forest":      get_random_forest(),
            "xgboost":            get_xgboost_model(),
        }

        # --- EVALUATION (sklearn models) ---

        results = {
            name: evaluate_model(
                model, X_train, X_test, y_train, y_test
            )
            for name, model in models.items()
        }

        # --- ARIMA ---

        from app.ml.models.arima_model import evaluate_arima

        # ВАЖНО: ARIMA строится на полном ежедневном ряду (daily),
        # а НЕ на df после make_features + dropna().
        # После dropna() выпадают первые ~364 строк (lag364 = NaN),
        # поэтому sklearn-модели и ARIMA сравнивались бы на разных
        # периодах — сравнение было бы нечестным.
        # ARIMA не нуждается в feature engineering — только в чистом
        # числовом ряду с DatetimeIndex.
        arima_series = pd.Series(
            daily["revenue"].values.astype(float),
            index=pd.to_datetime(daily["date"]),
        )
        # Та же пропорция 80/20, что и у sklearn-моделей
        arima_test_size = int(len(daily) * 0.2)
        arima_mae, arima_mape, arima_rmse = evaluate_arima(
            arima_series, arima_test_size, event_dates=event_dates
        )
        results["arima"] = {
            "mae":  arima_mae,
            "mape": arima_mape,
            "rmse": arima_rmse,
        }

        return results

    except SQLAlchemyError:

        logger.exception(
            "Database error during model comparison"
        )

        raise

    except Exception:

        logger.exception(
            "Model comparison failed"
        )

        raise