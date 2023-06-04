import datetime

import pytest
from common.access_level import AccessLevel
from common.authorizers.album_edit_authorizer import AlbumEditAuthorizer
from common.authorizers.event_edit_authorizer import EventEditAuthorizer
from common.authorizers.host_authorizer import HostAuthorizer
from common.authorizers import authorization_handler
from common.database_models.user import User
from functions.createEventRegistration.handler import handle as create_event_registration_handle

from test.src.test_database import TestDatabase


@pytest.mark.parametrize("groups, expected",
                         [("host", True), ("[host]", True), ("[host, user]", True), ("user", False)])
def test_host_authorizer(groups, expected):
    authorizer = [HostAuthorizer(groups)]
    assert authorization_handler.handle(authorizer) == expected


class TestAuthorizers(TestDatabase):

    def test_event_edit_authorizer(self):
        conn = self.get_conn()

        user_id = 36
        user_id_read_access = 72
        sub = 'ddfaeada'
        sub_read_access = 'ddfaeada_read'
        email = 'mhmm@hotmail.com'
        photo_key = '36.png'

        user = User({'user_id': user_id, 'email': email, 'profile_photo_key': photo_key, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)
        read_access_user = User({'user_id': user_id_read_access, 'sub': sub_read_access})
        self.run_sql(read_access_user.to_insert_string(), fetch=False)

        event_id = 18
        event_name = "test_event"
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)

        _ = create_event_registration_handle(conn, sub, event_id, AccessLevel.EDIT)
        _ = create_event_registration_handle(conn, sub_read_access, event_id, AccessLevel.READ)

        params = [(event_id, sub, True), (event_id, sub_read_access, False), (event_id, "random_sub", False),
                  (54, "random_sub", False)]

        for event_id, sub, expected in params:
            authorizer = EventEditAuthorizer(conn, event_id, sub)
            assert authorizer.authorize() == expected, "event_id %s and sub %s should be %s" % (event_id, sub, expected)

    def test_album_edit_authorizer(self):
        conn = self.get_conn()

        user_id = 36
        user_id_read_access = 72
        sub = 'ddfaeada'
        sub_read_access = 'ddfaeada_read'
        email = 'mhmm@hotmail.com'
        photo_key = '36.png'

        user = User({'user_id': user_id, 'email': email, 'profile_photo_key': photo_key, 'sub': sub})
        self.run_sql(user.to_insert_string(), fetch=False)
        read_access_user = User({'user_id': user_id_read_access, 'sub': sub_read_access})
        self.run_sql(read_access_user.to_insert_string(), fetch=False)

        event_id = 18
        album_id = 36
        event_name = "test_event"
        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, event_name, datetime.datetime.now()), fetch=False)
        self.run_sql(
            "INSERT INTO albums (id, event_id) VALUES (%s, %s)" % (album_id, event_id), fetch=False
        )

        _ = create_event_registration_handle(conn, sub, event_id, AccessLevel.EDIT)
        _ = create_event_registration_handle(conn, sub_read_access, event_id, AccessLevel.READ)

        params = [(album_id, sub, True), (album_id, sub_read_access, False), (album_id, "random_sub", False),
                  (54, "random_sub", False)]

        for album_id, sub, expected in params:
            authorizer = AlbumEditAuthorizer(conn, album_id, sub)
            assert authorizer.authorize() == expected, "album_id %s and sub %s should be %s" % (album_id, sub, expected)
