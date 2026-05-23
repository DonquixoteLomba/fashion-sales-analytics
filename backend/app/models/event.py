from sqlalchemy import (
    Column,
    Integer,
    Date,
    String,
    DateTime
)

from datetime import (
    datetime,
    timezone
)

from app.db.base import Base


class Event(Base):

    __tablename__ = "events"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    date = Column(
        Date,
        nullable=False,
        index=True
    )

    description = Column(
        String(500),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda:
            datetime.now(timezone.utc)
    )

    def __repr__(self):

        return (
            f"<Event("
            f"id={self.id}, "
            f"date={self.date}, "
            f"description='{self.description}'"
            f")>"
        )