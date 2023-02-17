from unittest.mock import MagicMock, patch
from functions.sendMatches.handler import get_body, handle
from collections import namedtuple
from common.user import User


Twilio_Message = namedtuple("Twilio_Message", ["error_code"])


@patch('functions.sendMatches.handler.update_delivery_status')
@patch('functions.sendMatches.handler.has_sent_match')
@patch('functions.sendMatches.handler.get_user_to_unsent_matches')
def test_send_matches(get_user_to_unsent_matches, has_sent_match, update_delivery_status):
    conn = MagicMock()
    ses_client = MagicMock()
    twilio = MagicMock()
    twilio.messages.create.return_value = Twilio_Message(False)

    user18 = User({'user_id': 18, 'email': '18@hotmail.com', 'phone_number': '1840223113'})
    user36 = User({'user_id': 36, 'email': '36@hotmail.com'})

    get_user_to_unsent_matches.return_value = {'18': user18, '36': user36}
    has_sent_match.return_value = True

    ret = handle(conn, ses_client, twilio)

    assert ret.get("statusCode") == 200
    update_delivery_status.assert_called_once_with(['18', '36'], [], conn)

    ses_client.send_email.assert_called_once()
    twilio.messages.create.assert_called_once()
