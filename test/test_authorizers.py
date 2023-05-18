import pytest
from common.authorizers.host_authorizer import HostAuthorizer
from common.authorizers import authorization_handler

from test.src.mock_database import TestDatabase


class TestAuthorizers(TestDatabase):

    @pytest.mark.parametrize("groups,expected", [("host", True), ("[host]", True), ("user", False)])
    def test_host_authorizer(self, groups, expected):
        authorizer = HostAuthorizer(groups)
        assert authorization_handler.handle(authorizer) == expected
