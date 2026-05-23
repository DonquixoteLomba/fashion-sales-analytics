from pydantic import BaseModel, Field
from datetime import date


class EventCreateRequest(
    BaseModel
):

    date: date

    description: str = Field(
        ...,
        min_length=1,
        max_length=500
    )


class EventResponse(
    BaseModel
):

    id: int

    date: date

    description: str

    class Config:

        from_attributes = True