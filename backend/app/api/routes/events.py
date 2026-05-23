from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from typing import List

from app.db.session import get_db

from app.schemas.events import (
    EventCreateRequest,
    EventResponse
)

from app.services.events_service import (
    create_event,
    get_all_events,
    delete_event,
)


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# --- CREATE EVENT ---

@router.post(
    "/",
    response_model=EventResponse
)
def create_new_event(
    event_data: EventCreateRequest,
    db: Session = Depends(get_db)
):

    try:

        return create_event(
            db=db,
            event_data=event_data
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to create event"
        )


# --- GET EVENTS ---

@router.get(
    "/",
    response_model=List[EventResponse]
)
def get_events(
    db: Session = Depends(get_db)
):

    try:

        return get_all_events(db)

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to load events"
        )


# --- DELETE EVENT ---

@router.delete("/{event_id}")
def remove_event(
    event_id: int,
    db: Session = Depends(get_db)
):

    try:

        result = delete_event(db, event_id)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )

        return {"message": "Event deleted"}

    except HTTPException:
        raise

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to delete event"
        )