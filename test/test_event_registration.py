import datetime
import json

from common.user import User

from functions.createEventRegistration.handler import handle as create_event_registration_handle
from functions.getEventRegistration.handler import handle as get_event_registration_handle
from test.src.mock_database import TestDatabase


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
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, "test_event", datetime.datetime.now()), fetch=False)

        _ = create_event_registration_handle(conn, sub, event_id)
        ret = get_event_registration_handle(conn, sub)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'email': email}