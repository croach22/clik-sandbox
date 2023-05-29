import base64
import json
from random import randint
from unittest.mock import MagicMock

from common.utils.s3_utils import build_s3_album_link, ALBUM_COVER_PHOTO_BUCKET, build_s3_cover_photo_link
from moto import mock_s3

from common.user import User
from functions.event import delete_handler, get_handler, post_handler, put_handler
from test.src.test_database import TestDatabase
from test.src.test_s3 import TestS3


class TestEvents(TestDatabase, TestS3):
    @mock_s3
    def test_create_event(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()
        lambda_client = MagicMock()

        user_id = 36
        sub = 'ddfaeada'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        event_name = "test_event"
        cover_photo = base64.b64encode(b'abc')
        event_payload = {'cover_photo': cover_photo, 'name': event_name}

        post_resp = post_handler.handle(conn, s3_client, lambda_client, sub, event_payload)

        assert post_resp.get("statusCode") == 200
        event_id = json.loads(post_resp.get('body')).get('event_id')
        assert event_id is not None

        get_resp = get_handler.handle(conn, event_id)
        assert get_resp.get("statusCode") == 200
        event = json.loads(get_resp.get('body')).get('event')
        assert event.get('id') == event_id
        assert event.get('name') == event_name
        assert event.get('displayable')

        expected = [event.get('cover_photo_url')]
        actual = [build_s3_cover_photo_link(key) for key in self.list_objects(s3_client, ALBUM_COVER_PHOTO_BUCKET)]
        assert expected == actual

        assert lambda_client.invoke.call_count == 2

    @mock_s3
    def test_update_event(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()
        lambda_client = MagicMock()

        user_id = 36
        sub = 'ddfaeada'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        event_name = "test_event"
        event_type = "turtles"
        location = "pond"
        cover_photo = base64.b64encode(b'abc')
        event_payload = {'cover_photo': cover_photo, 'name': event_name, 'type': event_type, 'location': location}

        post_resp = post_handler.handle(conn, s3_client, lambda_client, sub, event_payload)

        assert post_resp.get("statusCode") == 200
        event_id = json.loads(post_resp.get('body')).get('event_id')
        assert event_id is not None

        original_get_resp = get_handler.handle(conn, event_id)
        original_event = json.loads(original_get_resp.get('body')).get('event')

        updated_event_name = "updated_event"
        updated_cover_photo = base64.b64encode(b'def')
        updated_location = "swamp"
        update_payload = {'event_id': event_id, 'cover_photo': updated_cover_photo, 'name': updated_event_name,
                          'location': updated_location
                          }

        update_resp = put_handler.handle(conn, s3_client, sub, update_payload)
        assert update_resp.get("statusCode") == 200

        get_resp = get_handler.handle(conn, event_id)
        assert get_resp.get("statusCode") == 200
        event = json.loads(get_resp.get('body')).get('event')
        assert event.get('id') == event_id
        assert event.get('name') == updated_event_name
        assert event.get('location') == updated_location
        assert event.get('type') == event_type  # not updated
        assert event.get('displayable')

        actual = [build_s3_cover_photo_link(key) for key in self.list_objects(s3_client, ALBUM_COVER_PHOTO_BUCKET)]
        assert event.get('cover_photo_url') in actual

        assert original_event.get('created_time') == event.get('created_time')

    @mock_s3
    def test_update_event_not_found(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()

        user_id = 36
        sub = 'ddfaeada'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        non_existent_event_id = randint(0, 1000)

        updated_event_name = "updated_event"
        updated_cover_photo = base64.b64encode(b'def')
        update_payload = {'event_id': non_existent_event_id, 'cover_photo': updated_cover_photo,
                          'name': updated_event_name}

        update_resp = put_handler.handle(conn, s3_client, sub, update_payload)
        assert update_resp.get("statusCode") == 404

    @mock_s3
    def test_delete_event(self):
        conn = self.get_conn()
        s3_client = self.get_s3_client()
        lambda_client = MagicMock()

        user_id = 36
        sub = 'ddfaeada'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        event_name = "test_event"
        event_type = "turtles"
        cover_photo = base64.b64encode(b'abc')
        event_payload = {'cover_photo': cover_photo, 'name': event_name, 'type': event_type}

        post_resp = post_handler.handle(conn, s3_client, lambda_client, sub, event_payload)

        assert post_resp.get("statusCode") == 200
        event_id = json.loads(post_resp.get('body')).get('event_id')
        assert event_id is not None

        get_resp = get_handler.handle(conn, event_id)
        assert get_resp.get("statusCode") == 200

        delete_resp = delete_handler.handle(conn, event_id)
        assert delete_resp.get("statusCode") == 200

        # Get should be 404, delete should be 204 after the event has been deleted
        get_resp = get_handler.handle(conn, event_id)
        assert get_resp.get("statusCode") == 404

        delete_resp = delete_handler.handle(conn, event_id)
        assert delete_resp.get("statusCode") == 204
