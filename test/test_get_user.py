import json
from unittest.mock import MagicMock, patch
from functions.getUser.handler import format_link, handle


def test_user_create():
    conn = MagicMock()

    user_id = 36
    email = 'mhmm@hotmail.com'
    photo_key = '36.png'

    with patch('common.db.execute_query_all', return_value=[(email, photo_key)]) as mock_exec:
        ret = handle(conn, user_id)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    assert json.loads(ret.get("body")) == {'email': email, 'profile_photo_link': format_link(photo_key)}