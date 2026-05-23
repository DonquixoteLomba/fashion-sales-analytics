import io
import logging

import matplotlib.pyplot as plt

from fastapi.responses import (
    StreamingResponse
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.sale import Sale

from app.ml.pipeline import (
    train_and_forecast
)

from app.utils.data_preparation import (
    prepare_daily_sales_dataframe,
    load_event_dates,
)


logger = logging.getLogger(__name__)


# --- GENERATE FORECAST PLOT ---

def generate_forecast_plot(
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

        # --- FORECAST ---

        event_dates = load_event_dates(db)

        _, _, _, _, comparison = (
            train_and_forecast(
                daily,
                event_dates=event_dates,
            )
        )

        dates = [
            item["date"]
            for item in comparison
        ]

        actual = [
            item["actual"]
            for item in comparison
        ]

        predicted = [
            item["predicted"]
            for item in comparison
        ]

        # --- PLOT ---

        fig, ax = plt.subplots(
            figsize=(12, 5)
        )

        ax.plot(
            dates,
            actual,
            label="Actual"
        )

        ax.plot(
            dates,
            predicted,
            label="Predicted"
        )

        ax.set_title(
            "Sales Forecast Comparison"
        )

        ax.set_xlabel("Date")

        ax.set_ylabel("Revenue")

        ax.legend()

        plt.xticks(rotation=45)

        plt.tight_layout()

        # --- SAVE TO BUFFER ---

        buffer = io.BytesIO()

        fig.savefig(
            buffer,
            format="png"
        )

        plt.close(fig)

        buffer.seek(0)

        return StreamingResponse(
            buffer,
            media_type="image/png"
        )

    except SQLAlchemyError:

        logger.exception(
            "Database error during plot generation"
        )

        raise

    except Exception:

        logger.exception(
            "Forecast plot generation failed"
        )

        raise