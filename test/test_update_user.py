import json

from common.database_models.user import User
from functions.updateUser.handler import handle
from test.src.test_database import TestDatabase


class TestUpdateUser(TestDatabase):
    def test_user_update(self):
        conn = self.get_conn()

        user_id = 36
        sub = '3253d3e'

        user = User({'user_id': user_id, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        phone_number = '1234567889'

        ret = handle(conn, sub, phone_number)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")) == {'user_id': user_id}

        ret = self.run_sql("SELECT id, sub FROM users WHERE phone_number='%s'" % phone_number)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], user_id)
        self.assertEqual(ret[0][1], sub)
