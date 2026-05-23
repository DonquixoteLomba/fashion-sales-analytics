import logging
import pandas as pd
from sqlalchemy.orm import Session


logger = logging.getLogger(__name__)


def load_event_dates(db: Session) -> set[str]:
    """
    Возвращает множество дат событий в формате 'YYYY-MM-DD'.
    Используется во всех ML-сервисах для построения признака is_event.
    """
    from app.models.event import Event
    events = db.query(Event).all()
    return {str(e.date) for e in events}


# --- PREPARE DAILY SALES DATAFRAME ---

def prepare_daily_sales_dataframe(
    sales
) -> pd.DataFrame:

    try:

        data = [

            {
                "date": sale.sale_date,

                "revenue": float(sale.revenue)
            }

            for sale in sales
        ]

        df = pd.DataFrame(data)

        if df.empty:

            raise ValueError(
                "No data to prepare"
            )

        # --- DATE NORMALIZATION ---

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["date"]
        )

        # --- DAILY AGGREGATION ---

        daily = (

            df.groupby(
                df["date"].dt.date
            )["revenue"]

            .sum()

            .reset_index()
        )

        daily.columns = [
            "date",
            "revenue"
        ]

        daily["date"] = pd.to_datetime(
            daily["date"]
        )

        daily = daily.sort_values(
            "date"
        )

        return daily

    except Exception:

        logger.exception(
            "Failed to prepare daily sales dataframe"
        )

        raise