import json
import phonenumbers
from unittest.mock import ANY, MagicMock, Mock

from common.database_models.user import User
from functions.authenticate.handler import handle, normalize_phone_number
from test.src.test_database import TestDatabase

client_id = 'dlksjdewnc'
session_id = 'cadfwedsa'
user_sub = '32dfdsqlda'


class TestAuthenticate(TestDatabase):

    def setUp(self):
        super().setUp()

        self.cognito_client: MagicMock = self.get_cognito_client()
        self.conn = self.get_conn()

    def get_cognito_client(self):
        cognito_client = MagicMock()
        cognito_client.sign_up = Mock(name="sign_up")
        cognito_client.sign_up.return_value = {'UserSub': user_sub}
        cognito_client.initiate_auth = Mock(name="initiate_auth")
        cognito_client.initiate_auth.return_value = {'Session': session_id}

        return cognito_client

    def test_user_sign_up(self):
        phone_number = '+41446681800'

        ret = handle(self.conn, self.cognito_client, client_id, phone_number)

        assert ret.get("statusCode") == 200
        assert json.loads(ret.get("body")).get("session") == session_id
        self.cognito_client.sign_up.assert_called_once()

    def test_invalid_phone_numbers(self):
        cases = {
            'number too short': '231',
            'number too long': '3209332159312521'
        }

        for reason, phone_number in cases.items():
            ret = handle(self.conn, self.cognito_client, client_id, phone_number)
            assert ret.get("statusCode") == 400
            assert ret.get("body") == "Invalid phone number"

    def test_normalize_phone_number(self):
        normalized_phone_number = "+15555551234"

        non_normal_phone_numbers = [
            '+15555551234',
            '5555551234',
            '555-555-1234',
            '(555) 555-1234',
            '+1 (555) 555-1234'
        ]

        for pn in non_normal_phone_numbers:
            phone_number = phonenumbers.parse(pn, 'US')
            assert normalize_phone_number(phone_number) == normalized_phone_number

    def test_signup_idempotent(self):
        normalized_phone_number = "+18552432829"

        phone_number_1 = '8552432829'
        phone_number_2 = '(855) 243-2829'

        ret = handle(self.conn, self.cognito_client, client_id, phone_number_1)
        assert ret.get("statusCode") == 200

        ret = handle(self.conn, self.cognito_client, client_id, phone_number_2)

        assert ret.get("statusCode") == 200
        self.cognito_client.sign_up.assert_called_once_with(Username=normalized_phone_number,
                                                            ClientId='dlksjdewnc',
                                                            Password=ANY)

        ret = self.run_sql("SELECT sub, user_pool FROM users WHERE phone_number='%s'" % normalized_phone_number)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], user_sub)
        self.assertEqual(ret[0][1], "clik-user-pool-3")

    def test_connect_to_existing_user(self):
        normalized_phone_number = "+18552432829"
        previous_sub = '32daldkjfeq'

        # User exists in the database
        user = User({"id": 1, "phone_number": "+18552432829", "sub": previous_sub})
        self.run_query(user.to_insert_query())

        # And then hits the auth endpoint for the first time
        ret = handle(self.conn, self.cognito_client, client_id, normalized_phone_number)

        # User should have the same id but a new sub and user_pool
        ret = self.run_sql("SELECT id, sub, user_pool FROM users WHERE phone_number='%s'" % normalized_phone_number)
        self.assertEqual(len(ret), 1)
        self.assertEqual(ret[0][0], 1)
        self.assertEqual(ret[0][1], user_sub)
        self.assertEqual(ret[0][2], "clik-user-pool-3")
