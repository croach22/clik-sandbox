import datetime
import json

from common.database_models.album import Album
from common.photo import Photo
from common.utils.s3_utils import build_s3_album_key, build_s3_album_link
from functions.getEventPhotos.handler import handle
from test.src.test_database import TestDatabase


class TestGetEventPhotos(TestDatabase):
    def test_user_create(self):
        conn = self.get_conn()
        event_id = 3

        self.run_sql(
            "INSERT INTO events (id, name, created_time) VALUES (%s, '%s', '%s')" %
            (event_id, "test_event", datetime.datetime.now()), fetch=False)

        album_id_1 = self.run_query(Album("album_one", event_id).to_insert_query())[0][0]
        album_id_2 = self.run_query(Album("album_two", event_id).to_insert_query())[0][0]

        photo_id_1 = self.run_sql(Photo(dict(album_id=album_id_1)).to_insert_string())[0][0]
        photo_id_2 = self.run_sql(Photo(dict(album_id=album_id_2)).to_insert_string())[0][0]

        ret = handle(conn, event_id)

        assert ret.get("statusCode") == 200
        match_links = json.loads(ret.get("body")).get('match_links')
        assert len(match_links) == 2
        assert build_s3_album_link(build_s3_album_key(album_id_1, photo_id_1)) in match_links
        assert build_s3_album_link(build_s3_album_key(album_id_2, photo_id_2)) in match_links
