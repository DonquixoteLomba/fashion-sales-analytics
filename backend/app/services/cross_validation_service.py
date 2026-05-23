import logging
import numpy as np

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.sale import Sale
from app.ml.features import make_features
from app.ml.cross_validation import cross_validate_time_series
from app.ml.model_registry import MODELS, get_model_by_name
from app.utils.data_preparation import prepare_daily_sales_dataframe, load_event_dates


logger = logging.getLogger(__name__)

N_SPLITS = 5


def run_cross_validation(db: Session, model_name: str) -> dict:

    try:

        if model_name not in MODELS:
            raise ValueError(f"Unsupported model: {model_name}")

        sales = db.query(Sale).all()

        if not sales:
            raise ValueError("No sales data available")

        daily = prepare_daily_sales_dataframe(sales)
        event_dates = load_event_dates(db)
        df = make_features(daily, event_dates=event_dates).dropna()

        min_required = N_SPLITS * 2 + 10
        if len(df) < min_required:
            raise ValueError(
                f"Not enough data for {N_SPLITS}-fold CV "
                f"(need ≥{min_required} rows, got {len(df)})"
            )

        folds = cross_validate_time_series(
            df=df,
            model_factory=lambda: get_model_by_name(model_name),
            n_splits=N_SPLITS,
        )

        maes  = [f["mae"]  for f in folds]
        mapes = [f["mape"] for f in folds]
        rmses = [f["rmse"] for f in folds]

        return {
            "model_name": model_name,
            "n_splits":   N_SPLITS,
            "folds":      folds,
            "mean_mae":   round(float(np.mean(maes)),  2),
            "std_mae":    round(float(np.std(maes)),   2),
            "mean_mape":  round(float(np.mean(mapes)), 2),
            "std_mape":   round(float(np.std(mapes)),  2),
            "mean_rmse":  round(float(np.mean(rmses)), 2),
            "std_rmse":   round(float(np.std(rmses)),  2),
        }

    except SQLAlchemyError:
        logger.exception("Database error during cross-validation")
        raise

    except Exception:
        logger.exception("Cross-validation failed")
        raise
