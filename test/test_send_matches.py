import datetime
from unittest.mock import MagicMock, patch

from common.database_models.album import Album
from common.face_match import FaceMatch
from common.photo import Photo
from common.database_models.user import User
from functions.sendMatches.handler import handle, get_body
from collections import namedtuple

from test.src.test_database import TestDatabase

Twilio_Message = namedtuple("Twilio_Message", ["error_code"])


class TestSendMatches(TestDatabase):
    def test_send_matches(self):
        conn = self.get_conn()
        twilio = MagicMock()
        twilio.messages.create.return_value = Twilio_Message(False)

        event_id = 3
        event_name = "test_event"
        user_id = 36
        phone_number = '877kars4kids'

        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)
        album_id = self.run_query(Album("album_one", event_id).to_insert_query())[0][0]
        photo_id = self.run_sql(Photo(dict(album_id=album_id)).to_insert_string())[0][0]

        user = User({'user_id': user_id, 'phone_number': phone_number})
        self.run_query(user.to_insert_query())

        fm = FaceMatch(user_id, None, photo_id, 0.9)
        self.run_sql(fm.to_insert_string(), fetch=False)

        ret = handle(conn, twilio)

        assert ret.get("statusCode") == 200
        message = get_body(True, event_name, event_id)
        twilio.messages.create.assert_called_once_with(body=message, from_='+18623525429', to=phone_number)

    def test_send_matches_no_phone(self):
        conn = self.get_conn()
        twilio = MagicMock()
        twilio.messages.create.side_effect = Exception("To phone number required")

        event_id = 3
        event_name = "test_event"
        user_id = 36

        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)
        album_id = self.run_query(Album("album_one", event_id).to_insert_query())[0][0]
        photo_id = self.run_sql(Photo(dict(album_id=album_id)).to_insert_string())[0][0]

        user = User({'user_id': user_id})
        self.run_query(user.to_insert_query())

        fm = FaceMatch(user_id, None, photo_id, 0.9)
        self.run_sql(fm.to_insert_string(), fetch=False)

        ret = handle(conn, twilio)

        assert ret.get("statusCode") == 200
