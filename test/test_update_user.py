import json
from unittest.mock import MagicMock, patch
from functions.updateUser.handler import handle


def test_user_create():
    conn = MagicMock()

    user_id = 36
    sub = '3253d3e'
    phone_number = '1234567889'

    with patch('common.db.execute_query', return_value=(user_id)) as mock_exec:
        ret = handle(conn, sub, phone_number)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    assert json.loads(ret.get("body")) == {'user_id': user_id}