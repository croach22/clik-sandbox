import datetime
import json
from unittest.mock import MagicMock, patch

from functions.createAlbum.handler import handle
from test.src.test_database import TestDatabase


class TestCreateAlbum(TestDatabase):
    def test_album_create(self):
        conn = self.get_conn()

        event_id = 18
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, "test_event", datetime.datetime.now()), fetch=False)

        ret = handle(conn, "toastyAlbum", event_id)

        assert ret.get("statusCode") == 200
        album_id = json.loads(ret.get("body")).get("album_id")

    def test_album_create_failed(self):
        conn = MagicMock()

        album_id = 18

        def raise_exception():
            raise Exception("Database failed to connect")

        with patch('common.db.execute_query', side_effect=raise_exception) as mock_exec:
            ret = handle(conn, "soggyAlbum", album_id)
            mock_exec.assert_called_once()

        assert ret.get("statusCode") == 500
