import logging

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.sale import Sale

from app.ml.features import make_features
from app.ml.models.random_forest import get_random_forest
from app.ml.constants import FEATURES

from app.utils.data_preparation import prepare_daily_sales_dataframe, load_event_dates


logger = logging.getLogger(__name__)


def get_feature_importance(db: Session) -> list[dict]:

    try:

        sales = db.query(Sale).all()

        if not sales:
            raise ValueError("No sales data available")

        daily = prepare_daily_sales_dataframe(sales)

        event_dates = load_event_dates(db)
        df = make_features(daily, event_dates=event_dates)
        df = df.dropna()

        if len(df) < 10:
            raise ValueError("Not enough data for feature importance")

        X = df[FEATURES]
        y = df["revenue"].astype(float)

        model = get_random_forest()
        model.fit(X, y)

        importances = model.named_steps["model"].feature_importances_

        result = sorted(
            [
                {"feature": feat, "importance": round(float(imp), 4)}
                for feat, imp in zip(FEATURES, importances)
            ],
            key=lambda x: x["importance"],
            reverse=True,
        )

        return result

    except SQLAlchemyError:
        logger.exception("Database error during feature importance")
        raise

    except Exception:
        logger.exception("Feature importance failed")
        raise
