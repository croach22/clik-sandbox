import datetime
from dataclasses import dataclass
from common import db


# Might be cleaner to just denormalize this data at the db level
@dataclass
class DenormedPhoto:
    id: int
    album_id: int
    event_id: int
    user_id: int
    created_time: str


def get_denormed_photo(photo_id: int, db_conn):
    sql = (
        """SELECT p.id, p.album_id, a.event_id, p.user_id, p.created_time FROM photos p
                INNER JOIN albums a on p.album_id = a.id
                WHERE p.id = %s;
            """
        % photo_id
    )

    res = db.execute_query_all(db_conn, sql)
    print(res)
    if res:
        return DenormedPhoto(*res[0])


def quoted(val):
    if val is None:
        return val
    else:
        return "'%s'" % val


class Photo:
    def __init__(self, dict_in: dict):
        self.album_id = dict_in.get("album_id")
        self.user_id = dict_in.get("user_id")
        self.created_time = "TIMESTAMP '%s'" % datetime.datetime.now()

    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ", ".join(fields)
        values_str = ", ".join(values)
        sql = """INSERT INTO photos (%s) VALUES(%s) RETURNING id;""" % (
            fields_str,
            values_str,
        )

        return sql
