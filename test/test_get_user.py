import json

from common.database_models.user import User
from common.utils.s3_utils import build_s3_profile_link
from functions.getUser.handler import handle
from test.src.test_database import TestDatabase


class TestGetUser(TestDatabase):
    def test_user_create(self):
        conn = self.get_conn()

        user_id = 36
        email = 'mhmm@hotmail.com'
        photo_key = '36.png'

        user = User({'user_id': user_id, 'email': email, 'profile_photo_key': photo_key})
        self.run_sql(user.to_insert_string(), fetch=False)

        ret = handle(conn, user_id)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'email': email, 'profile_photo_link': build_s3_profile_link(photo_key)}
