from sqlalchemy import (
    Column,
    Integer,
    Date,
    Numeric,
    String,
    DateTime,
    UniqueConstraint,
    Float
)

from datetime import (
    datetime,
    timezone
)

from app.db.base import Base


class Forecast(Base):

    __tablename__ = "forecasts"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    forecast_date = Column(
        Date,
        nullable=False,
        index=True
    )

    predicted_value = Column(
        Numeric(14, 2),
        nullable=False
    )

    model_name = Column(
        String(100),
        nullable=False,
        index=True
    )

    mae = Column(
        Float,
        nullable=True
    )

    mape = Column(
        Float,
        nullable=True
    )

    rmse = Column(
        Float,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda:
            datetime.now(timezone.utc)
    )

    __table_args__ = (

        UniqueConstraint(
            "forecast_date",
            "model_name",
            name="uq_forecast_model_date"
        ),
    )

    def __repr__(self):

        return (
            f"<Forecast("
            f"id={self.id}, "
            f"date={self.forecast_date}, "
            f"model='{self.model_name}', "
            f"value={self.predicted_value}"
            f")>"
        )