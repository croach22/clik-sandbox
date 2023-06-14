import datetime
import logging

from common.database_models.database_model import DatabaseModel

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class Event(DatabaseModel):
    def table_name(self):
        return "events"

    def __init__(self, dict_in=None):
        if dict_in is None:
            dict_in = {}
        self.id = dict_in.get("event_id")
        self.name = dict_in.get("name")
        self.type = dict_in.get("type")
        self.cover_photo_url = dict_in.get("cover_photo_url")
        self.displayable = bool(
            dict_in.get("displayable")
            if dict_in.get("displayable") is not None
            else True
        )
        self.created_time = datetime.datetime.now()
        self.event_time = dict_in.get("event_time") or datetime.datetime.now()
        self.location = dict_in.get("location")
