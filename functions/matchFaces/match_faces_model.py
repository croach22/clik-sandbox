from pydantic import BaseModel
from typing import Optional


class MatchFacesModel(BaseModel):
    photo_id: Optional[int]
    user_id: Optional[int]
    collection_id: str
    bucket: str
    s3_key: str
    max_index_faces: int
    max_search_faces: int
    external_image_id: Optional[str]
