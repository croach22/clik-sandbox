import json

from common.database_models.user import User
from common.utils.s3_utils import build_s3_profile_link
from functions.getUser.handler import handle
from test.src.test_database import TestDatabase


class TestGetUser(TestDatabase):
    def test_user_create(self):
        conn = self.get_conn()

        user_id = 36
        user_id_2 = 360
        first_name = 'Garry'
        last_name = 'Flenderson'
        email = 'mhmm@hotmail.com'
        phone_number = '+1233456790'
        email_2 = 'ohya@hotmail.com'
        photo_key = '36.png'
        photo_key_2 = '72.png'

        user = User({'user_id': user_id,
                     'first_name': first_name,
                     'last_name': last_name,
                     'phone_number': phone_number,
                     'email': email,
                     'profile_photo_key': photo_key})
        user_2 = User({'user_id': user_id_2,
                      'email': email_2})
        self.run_query(user.to_insert_query())
        self.run_query(user_2.to_insert_query())

        ret = handle(conn, user_id)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'first_name': first_name,
                                               'last_name': last_name,
                                               'email': email,
                                               'phone_number': phone_number,
                                               'profile_photo_link': build_s3_profile_link(photo_key)}

        ret = handle(conn, user_id_2)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'email': email_2,
                                               'phone_number': None,
                                               'first_name': None,
                                               'last_name': None,
                                               'profile_photo_link': None}
