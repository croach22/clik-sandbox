from datetime import datetime
from pydantic import BaseModel, validator
from typing import Optional


class UserModel(BaseModel):
    sub: str
    user_id: Optional[int]
    first_name: Optional[str]
    last_name: Optional[str]
    email: Optional[str]
    phone_number: Optional[str]
    profile_photo_key: Optional[bool]
    profile_face_id: Optional[datetime]
    user_pool: Optional[str]
    user_type_id: Optional[int]
    created_time: Optional[datetime]
    modified_time: Optional[datetime]

    @validator("*", pre=True)
    def null_str(cls, v):
        if v == "null" or v == "":
            return None
        return v
