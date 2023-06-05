import json

from common.database_models.user import User
from functions.updateUser.handler import handle
from functions.updateUser.user_model import UserModel
from test.src.test_database import TestDatabase


class TestUpdateUser(TestDatabase):
    def test_update_phone_number(self):
        conn = self.get_conn()

        user_id = 36
        sub = '3253d3e'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_query(user.to_insert_query())

        phone_number = '1234567889'
        ret = handle(conn, UserModel(sub=sub, phone_number=phone_number))

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'user_id': user_id}

        r = self.run_sql("SELECT * FROM users")
        ret = self.run_sql("SELECT id, sub FROM users WHERE phone_number='%s'" % phone_number)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], user_id)
        self.assertEqual(ret[0][1], sub)

    def test_multi_updates(self):
        conn = self.get_conn()

        user_id, sub, phone_number = 36, '3253d3e', '1234567889'

        user = User({'user_id': user_id, 'sub': sub, 'phone_number': phone_number})
        self.run_query(user.to_insert_query())

        first_name, last_name, email = "patrick", "star", "rocks@hotmail.com"
        ret = handle(conn, UserModel(sub=sub, first_name=first_name, last_name=last_name, email=email))

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'user_id': user_id}

        user.select_from_id(conn, user_id)
        assert user.id == user_id
        assert user.sub == sub
        assert user.phone_number == phone_number
        assert user.first_name == first_name
        assert user.last_name == last_name
        assert user.email == email
