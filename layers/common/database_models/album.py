import datetime

from common.database_models.database_model import DatabaseModel


# select only 1 as default to upload to
def get_album_id_for_event(event_id: int):
    return (
        """SELECT a.id FROM albums a
    INNER JOIN events e on a.event_id = e.id
    WHERE e.id = %s
    LIMIT 1"""
        % event_id
    )


class Album(DatabaseModel):
    def table_name(self):
        return "albums"

    def __init__(self, name: str, event_id: int):
        self.name = name
        self.event_id = event_id
        self.created_time = datetime.datetime.now()
