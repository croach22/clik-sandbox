import json
from unittest.mock import MagicMock, patch
from common.user_match_links import format_link
from functions.getEventPhotos.handler import handle


def test_user_create():
    conn = MagicMock()
    event_id = 3

    with patch('common.db.execute_query_all', return_value=[['20', '40'], ['60', '80']]) as mock_exec:
        ret = handle(conn, event_id)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    match_links = json.loads(ret.get("body")).get('match_links')
    assert len(match_links) == 2
    assert format_link('20', '40') in match_links
    assert format_link('60', '80') in match_links
