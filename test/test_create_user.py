import json
from unittest.mock import MagicMock, patch
from functions.createUser.handler import handle


def test_user_create():
    conn = MagicMock()
    payload = {'first_name': 'beans', 'last_name': 'briggs', 'phone_number': '1112223333'}

    user_id = 36

    with patch('common.db.execute_query', return_value=user_id) as mock_exec:
        ret = handle(conn, payload)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    assert json.loads(ret.get("body")) == {'user_id': user_id}


def test_user_create_faileid():
    conn = MagicMock()
    payload = {'first_name': 'beans', 'last_name': 'briggs', 'phone_number': '1112223333'}

    user_id = 36

    def raise_exception():
        raise Exception("Database failed to connect")

    with patch('common.db.execute_query', side_effect=raise_exception) as mock_exec:
        ret = handle(conn, payload)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 500
