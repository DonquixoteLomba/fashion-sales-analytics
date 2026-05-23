from sqlalchemy.orm import Session

from app.models.event import Event

from app.schemas.events import (
    EventCreateRequest
)


def create_event(
    db: Session,
    event_data: EventCreateRequest
):

    event = Event(
        date=event_data.date,
        description=event_data.description
    )

    db.add(event)

    db.commit()

    db.refresh(event)

    return event


def get_all_events(
    db: Session
):

    return (
        db.query(Event)
        .order_by(Event.date.asc())
        .all()
    )


def delete_event(
    db: Session,
    event_id: int
):

    event = (
        db.query(Event)
        .filter(Event.id == event_id)
        .first()
    )

    if not event:
        return None

    db.delete(event)
    db.commit()
    return True