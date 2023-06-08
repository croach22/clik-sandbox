import datetime
import json
from unittest.mock import MagicMock, patch

from common.database_models.album import Album

from functions.createAlbum.handler import handle
from test.src.test_database import TestDatabase


class TestCreateAlbum(TestDatabase):
    def test_album_create(self):
        conn = self.get_conn()

        event_id = 18
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, "test_event", datetime.datetime.now()), fetch=False)

        album_name = "toastyAlbum\'s"
        ret = handle(conn, album_name, event_id)

        assert ret.get("statusCode") == 200
        album_id = json.loads(ret.get("body")).get("album_id")

        a = Album(None, None)
        a.select_from_id(conn, album_id)
        assert a.event_id == event_id
        assert a.name == album_name
