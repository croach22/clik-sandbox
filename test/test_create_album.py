import datetime
import json
from unittest.mock import MagicMock, patch

from common.s3_bucket import public_read_policy
from functions.createAlbum.handler import handle
from test.src.mock_database import TestDatabase


class TestCreateAlbum(TestDatabase):
    def test_album_create(self):
        conn = self.get_conn()
        s3_client = MagicMock()

        event_id = 18
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, "test_event", datetime.datetime.now()), fetch=False)

        ret = handle(conn, s3_client, "toastyAlbum", event_id)

        assert ret.get("statusCode") == 200
        album_id = json.loads(ret.get("body")).get("album_id")

        bucket_key = "album%s" % album_id
        s3_client.create_bucket.assert_called_once_with(Bucket=bucket_key)
        s3_client.put_bucket_policy.assert_called_once_with(Bucket=bucket_key, Policy=public_read_policy(bucket_key))

    def test_album_create_failed(self):
        conn = MagicMock()
        s3_client = MagicMock()

        album_id = 18

        def raise_exception():
            raise Exception("Database failed to connect")

        with patch('common.db.execute_query', side_effect=raise_exception) as mock_exec:
            ret = handle(conn, s3_client, "soggyAlbum", album_id)
            mock_exec.assert_called_once()

        assert ret.get("statusCode") == 500
