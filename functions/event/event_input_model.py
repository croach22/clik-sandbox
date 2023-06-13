from datetime import datetime
from pydantic import BaseModel, validator
from typing import Optional


class EventModel(BaseModel):
    event_id: Optional[int]
    name: Optional[str]
    type: Optional[str]
    cover_photo: Optional[str]
    cover_photo_url: Optional[str]
    displayable: Optional[bool]
    event_time: Optional[datetime]
    location: Optional[str]

    @validator("*", pre=True)
    def null_str(cls, v):
        if v == "null" or v == "":
            return None
        return v
