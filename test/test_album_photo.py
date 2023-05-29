import base64
import datetime
import json
from unittest.mock import MagicMock, patch

from common.user import User
from common.utils.s3_utils import ALBUM_BUCKET, build_s3_link, build_s3_album_key, build_s3_album_link

from functions.albumPhoto import delete_handler
from functions.albumPhoto.util import parse_s3_url
from functions.createAlbumPhoto.handler import handle as create_handle
from test.src.test_database import TestDatabase
from test.src.test_s3 import TestS3

from moto import mock_s3


class TestAlbumPhoto(TestDatabase, TestS3):
    @mock_s3
    def test_create_album_photo(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()
        lambda_client = MagicMock()

        album_id = 18
        user_id = 54
        image = base64.b64encode(b'abc')
        payload = {'album_id': album_id, 'user_id': user_id, 'image': image}

        user = User({'user_id': user_id})
        self.run_sql(user.to_insert_string(), fetch=False)
        self.run_sql(
            "INSERT INTO albums (id) VALUES (%s)" % album_id, fetch=False
        )

        ret = create_handle(conn, lambda_client, s3_client, payload)

        assert ret.get("statusCode") == 200
        photo_id = json.loads(ret.get("body")).get('photo_id')

        expected = [build_s3_album_link(build_s3_album_key(album_id, photo_id))]
        actual = [build_s3_album_link(key) for key in self.list_objects(s3_client, ALBUM_BUCKET)]
        assert set(expected) == set(actual)

        lambda_client.invoke.called_once()

    @mock_s3
    def test_delete_album_photo(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()
        lambda_client = MagicMock()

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

        actual = [build_s3_album_link(key) for key in self.list_objects(s3_client, ALBUM_BUCKET)]
        assert [] == actual

        assert self.run_sql(
            "SELECT * FROM photos WHERE id=%s" % photo_id
        ) == []

    def test_parse_url(self):
        assert parse_s3_url("https://clikalbumphotos.s3.amazonaws.com/1/2.png") == (1, 2)
        assert parse_s3_url("https://clikalbumphotos.s3.amazonaws.com/1/2.png") != ("1", "2")
