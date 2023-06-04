import json
from unittest.mock import patch

from common.database_models.user import User
from functions.getMatches.handler import handle
from test.src.test_database import TestDatabase


class TestGetMatches(TestDatabase):
    def test_get_matches(self):
        conn = self.get_conn()
        sub = '3dlkd2d'
        user_id = 54
        event_id = 72

        user = User({'user_id': user_id, 'first_name': 'benjamin', 'last_name': 'button', 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)

        match_links = ['s3://fun.png', 's3://right.png']

        with patch('functions.getMatches.handler.get_user_match_links', return_value=match_links) as mock_links:
            ret = handle(conn, sub, event_id)
            mock_links.assert_called_once()

        assert ret.get("statusCode") == 200
        payload = json.loads(ret.get("body"))
        assert set(payload.get("match_links")) == set(match_links)
        assert payload.get("user_metadata") == {"first_name": 'benjamin', "last_name": 'button'}
