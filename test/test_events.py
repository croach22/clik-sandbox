import base64
import datetime
import json
from unittest.mock import MagicMock

from common.access_level import AccessLevel
from common.user import User
from functions.events import get_handler, post_handler
from test.src.mock_database import TestDatabase


class TestEvents(TestDatabase):
    def test_create_event(self):
        conn = self.get_conn()
        lambda_client = MagicMock()
        s3_client = MagicMock()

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

        get_resp = get_handler.handle(conn, sub, event_id)
        assert get_resp.get("statusCode") == 200
        event = json.loads(get_resp.get('body')).get('event')
        assert event.get('id') == event_id
        assert event.get('name') == event_name
        assert event.get('displayable')

        assert s3_client.upload_fileobj.called_once()
        assert lambda_client.invoke.call_count == 2



