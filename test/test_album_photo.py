import base64
import datetime
import json
from unittest.mock import MagicMock, patch

from functions.albumPhoto import delete_handler
from functions.albumPhoto.util import parse_s3_url
from functions.createAlbumPhoto.handler import handle as create_handle
from test.src.mock_database import TestDatabase


def test_create_album_photo():
    conn = MagicMock()
    lambda_client = MagicMock()
    s3_client = MagicMock()

    album_id = 18
    photo_id = 36
    user_id = 54
    image = base64.b64encode(b'abc')
    payload = {'album_id': album_id, 'user_id': user_id, 'image': image}

    with patch('common.db.execute_query', return_value=photo_id) as mock_exec:
        ret = create_handle(conn, lambda_client, s3_client, payload)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    assert json.loads(ret.get("body")) == {'photo_id': photo_id}

    lambda_client.invoke.called_once()
    s3_client.upload_fileobj.called_once()

class TestAlbumPhoto(TestDatabase):
    def test_delete_album_photo(self):
        conn = self.get_conn()
        lambda_client = MagicMock()
        s3_client = MagicMock()

        sub = 'ddfaeada'

        event_id = 18
        album_id = 36
        event_name = "test_event"
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)
        self.run_sql(
            "INSERT INTO albums (id, event_id) VALUES (%s, %s)" % (album_id, event_id), fetch=False
        )

        image = base64.b64encode(b'abc')
        payload = {'album_id': album_id, 'image': image}
        ret = create_handle(conn, lambda_client, s3_client, payload)

        photo_id = json.loads(ret.get("body")).get("photo_id")

        ret = delete_handler.handle(conn, s3_client, album_id, photo_id)
        assert ret.get("statusCode") == 200

        ret = delete_handler.handle(conn, s3_client, album_id, photo_id)
        assert ret.get("statusCode") == 204

        s3_client.delete_object.called_once()

        assert self.run_sql(
            "SELECT * FROM photos WHERE id=%s" % photo_id
        ) == []

    def test_parse_url(self):
        assert parse_s3_url("https://album1.s3.amazonaws.com/2.png") == (1, 2)
        assert parse_s3_url("https://album1.s3.amazonaws.com/2.png") != ("1", "2")