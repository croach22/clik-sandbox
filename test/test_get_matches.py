import json
from unittest.mock import MagicMock, patch
from functions.getMatches.handler import handle


@patch('functions.getMatches.handler.update_delivery_status')
def test_get_matches(delivery_status_mock):
    conn = MagicMock()
    sub = '3dlkd2d'
    user_id = 54

    match_links = ['s3://fun.png', 's3://right.png']
    user_metadata = ['benjamin', 'button']

    with patch('functions.getMatches.handler.get_user_match_links', return_value=match_links) as mock_links, \
            patch('functions.getMatches.handler.get_user_metadata', return_value=user_metadata) as mock_metadata, \
                patch('common.db.execute_query', return_value=user_id):
        ret = handle(conn, user_id)
        mock_links.assert_called_once()
        mock_metadata.assert_called_once()
        delivery_status_mock.assert_called_once_with(user_id, conn)

    assert ret.get("statusCode") == 200
    payload = json.loads(ret.get("body"))
    assert payload.get("match_links") == match_links
    assert payload.get("user_metadata") == {"first_name": user_metadata[0], "last_name": user_metadata[1]}
