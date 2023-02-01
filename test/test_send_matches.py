from unittest.mock import MagicMock, patch
from functions.sendMatches.handler import handle
from collections import namedtuple


Twilio_Message = namedtuple("Twilio_Message", ["error_code"])


@patch('functions.sendMatches.handler.update_delivery_status')
@patch('functions.sendMatches.handler.has_sent_match')
@patch('functions.sendMatches.handler.get_phone_number')
@patch('functions.sendMatches.handler.get_user_to_unsent_matches')
def test_send_matches(get_user_to_unsent_matches, get_phone_number, has_sent_match, update_delivery_status):
    conn = MagicMock()
    twilio = MagicMock()
    twilio.messages.create.return_value = Twilio_Message(False)

    phone_number = '877kars4kids'

    def send_for_1(user_id, db_conn):
        return True if user_id == '1' else False

    get_user_to_unsent_matches.return_value = {'1': ['18', '36'], '2': ['54']}
    get_phone_number.return_value = phone_number
    has_sent_match.side_effect = send_for_1

    ret = handle(conn, twilio)

    assert ret.get("statusCode") == 200
    update_delivery_status.assert_called_once_with(['18', '36', '54'], [], conn)
