import datetime
from functions.postConfirmationSignup.handler import handle
from test.src.mock_database import TestDatabase


class TestPostConfirmationSignup(TestDatabase):
    def test_new_user_create(self):
        conn = self.get_conn()
        email = "beans@hotmail.com"
        sub = "n3ks090332sa"

        handle(conn, email, sub)

        ret = self.run_sql("SELECT email, sub FROM users WHERE email='%s'" % email)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], email)
        self.assertEqual(ret[0][1], sub)

    def test_user_create_exists(self):
        conn = self.get_conn()
        email = "beans@hotmail.com"
        sub = "n3ks090332sa"
        phone_number = "34280422342"

        self.run_sql("INSERT INTO users (email, phone_number, user_type_id, created_time) VALUES ('%s', '%s', %s, '%s')" %
                     (email, phone_number, 1, datetime.datetime.now()), fetch=False)

        handle(conn, email, sub)

        ret = self.run_sql("SELECT email, sub, phone_number FROM users WHERE email='%s'" % email)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], email)
        self.assertEqual(ret[0][1], sub)
        self.assertEqual(ret[0][2], phone_number)
