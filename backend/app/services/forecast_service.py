import logging
import time as _time

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from datetime import datetime, date, time
from typing import Optional

from app.models.sale import Sale
from app.models.forecast import Forecast
from app.models.event import Event

from app.ml.pipeline import (
    train_and_forecast
)

from app.utils.data_preparation import (
    prepare_daily_sales_dataframe,
    load_event_dates,
)

from app.utils.cache import forecast_cache


logger = logging.getLogger(__name__)


# --- GENERATE FORECAST ---

def generate_forecast(

    db: Session,

    days: int = 7,

    model_name: str = "ridge",

    from_date: Optional[date] = None,

    to_date: Optional[date] = None
):

    cache_key = (model_name, days, str(from_date), str(to_date))

    cached = forecast_cache.get(cache_key)
    if cached is not None:
        logger.info("[CACHE HIT]  key=%s", cache_key)
        return {**cached, "cache_hit": True, "elapsed_ms": 0.0}

    t0 = _time.perf_counter()

    try:

        query = db.query(Sale)

        # --- FILTERS ---

        if from_date:

            query = query.filter(

                Sale.sale_date >=
                datetime.combine(
                    from_date,
                    time.min
                )
            )

        if to_date:

            query = query.filter(

                Sale.sale_date <=
                datetime.combine(
                    to_date,
                    time.max
                )
            )

        sales = query.all()

        if not sales:

            raise ValueError(
                "No sales data available"
            )

        daily = (
            prepare_daily_sales_dataframe(
                sales
            )
        )

        event_dates = load_event_dates(db)

        forecast, mae, mape, rmse, comparison = (
            train_and_forecast(
                daily,
                days_ahead=days,
                model_name=model_name,
                event_dates=event_dates,
            )
        )

        # --- SAVE FORECASTS ---

        for item in forecast:

            forecast_date = (
                datetime.strptime(
                    item["date"],
                    "%Y-%m-%d"
                ).date()
            )

            existing_forecast = (
                db.query(Forecast)
                .filter(
                    Forecast.forecast_date
                    == forecast_date,

                    Forecast.model_name
                    == model_name
                )
                .first()
            )

            # --- UPDATE ---

            if existing_forecast:

                existing_forecast.predicted_value = (
                    item["predicted_revenue"]
                )

                existing_forecast.mae  = mae
                existing_forecast.mape = mape
                existing_forecast.rmse = rmse

            # --- CREATE ---

            else:

                new_forecast = Forecast(

                    forecast_date=forecast_date,

                    predicted_value=item[
                        "predicted_revenue"
                    ],

                    model_name=model_name,

                    mae=mae,
                    mape=mape,
                    rmse=rmse,
                )

                db.add(new_forecast)

        db.commit()

        elapsed_ms = round((_time.perf_counter() - t0) * 1000, 1)
        logger.info("[CACHE MISS] key=%s  elapsed=%.0fms", cache_key, elapsed_ms)

        payload = {
            "mae":        mae,
            "mape":       mape,
            "rmse":       rmse,
            "forecast":   forecast,
            "comparison": comparison,
        }
        forecast_cache.set(cache_key, payload)

        return {**payload, "cache_hit": False, "elapsed_ms": elapsed_ms}

    except SQLAlchemyError:

        db.rollback()

        logger.exception(
            "Database error during forecast generation"
        )

        raise

    except Exception:

        db.rollback()

        logger.exception(
            "Forecast generation failed"
        )

        raise


# --- FORECAST HISTORY ---

def get_forecast_history(

    db: Session,

    limit: int = 100,

    offset: int = 0,

    model_name: Optional[str] = None
):

    try:

        query = db.query(Forecast)

        if model_name:

            query = query.filter(
                Forecast.model_name
                == model_name
            )

        forecasts = (

            query.order_by(
                Forecast.created_at.desc()
            )

            .offset(offset)

            .limit(limit)

            .all()
        )

        return forecasts

    except SQLAlchemyError:

        logger.exception(
            "Failed to load forecast history"
        )

        raise


# --- CLEAR FORECAST HISTORY ---

def clear_forecast_history(
    db: Session
):

    try:

        deleted = (
            db.query(Forecast)
            .delete()
        )

        db.commit()

        return {

            "message":
                "Forecast history cleared",

            "rows_deleted":
                deleted
        }

    except SQLAlchemyError:

        db.rollback()

        logger.exception(
            "Failed to clear forecast history"
        )

        raise


# --- FORECAST COMPARISON ---

def get_forecast_comparison(

    db: Session,

    model_name: str = "ridge",

    from_date: Optional[date] = None,

    to_date: Optional[date] = None
):

    try:

        query = db.query(Sale)

        # --- FILTERS ---

        if from_date:

            query = query.filter(

                Sale.sale_date >=
                datetime.combine(
                    from_date,
                    time.min
                )
            )

        if to_date:

            query = query.filter(

                Sale.sale_date <=
                datetime.combine(
                    to_date,
                    time.max
                )
            )

        sales = query.all()

        if not sales:

            raise ValueError(
                "No sales data available"
            )

        daily = (
            prepare_daily_sales_dataframe(
                sales
            )
        )

        event_dates = load_event_dates(db)

        _, mae, mape, rmse, comparison = (
            train_and_forecast(
                daily,
                model_name=model_name,
                event_dates=event_dates,
            )
        )

        events = (
            db.query(Event)
            .all()
        )

        event_map = {

            str(event.date):
                event.description

            for event in events
        }

        comparison_with_events = [

            {
                **row,

                "event":
                    event_map.get(
                        row["date"]
                    )
            }

            for row in comparison
        ]

        return {
            "mae":        mae,
            "mape":       mape,
            "rmse":       rmse,
            "comparison": comparison_with_events,
        }

    except SQLAlchemyError:

        logger.exception(
            "Database error during comparison"
        )

        raise

    except Exception:

        logger.exception(
            "Forecast comparison failed"
        )

        raise