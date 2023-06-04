import datetime
import json

from common.access_level import AccessLevel
from common.database_models.user import User

from functions.createEventRegistration.handler import handle as create_event_registration_handle
from functions.getEventRegistration.handler import handle as get_event_registration_handle
from test.src.test_database import TestDatabase


class TestEventRegistration(TestDatabase):
    def test_get_create_registration(self):
        conn = self.get_conn()

        user_id = 36
        sub = 'ddfaeada'
        email = 'mhmm@hotmail.com'
        photo_key = '36.png'

        user = User({'user_id': user_id, 'email': email, 'profile_photo_key': photo_key, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        event_id = 18
        event_name = "test_event"
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)

        _ = create_event_registration_handle(conn, sub, event_id, AccessLevel.EDIT)
        ret = get_event_registration_handle(conn, sub)

        assert ret.get("statusCode") == 200
        resp_body = json.loads(ret.get("body"))
        assert len(resp_body) == 1
        reg = resp_body['event_registrations'][0]
        assert reg.get("event_id") == event_id
        assert reg.get("event_name") == event_name
        assert reg.get("access_level") == AccessLevel.EDIT.value
