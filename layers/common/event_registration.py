import datetime

from common import db
from common.access_level import AccessLevel


def get_registered_events(user_id):
    sql = (
        """SELECT e.id, e.name, e.event_time, e.cover_photo_url, er.access_level
                FROM event_registrations er 
                INNER JOIN events e on e.id = er.event_id 
                WHERE user_id = %s;"""
        % user_id
    )

    return sql


def get_non_registered_events(user_id: int):
    return (
        """SELECT e.id, e.name, e.event_time, e.cover_photo_url FROM events e
    WHERE NOT EXISTS (
        SELECT
            FROM event_registrations er
            WHERE (e.id = er.event_id AND er.user_id = %s) OR e.displayable = false
        );"""
        % user_id
    )


def get_access_by_user_and_event(user_id: int, event_id: int) -> db.Query:
    sql_str = """SELECT access_level FROM event_registrations WHERE user_id = %s AND event_id = %s"""
    return db.Query(query_str=sql_str, values=(user_id, event_id))


def get_access_by_user_and_album(user_id: int, album_id: int) -> db.Query:
    sql_str = """
        SELECT er.access_level FROM event_registrations er
        INNER JOIN albums a on er.event_id = a.event_id
        WHERE er.user_id = %s AND a.id = %s"""
    return db.Query(query_str=sql_str, values=(user_id, album_id))


def quoted(val):
    if val is None:
        return val
    else:
        return "'%s'" % val


class EventRegistration:
    def __init__(
        self, event_id: int, user_id: int, access_level: AccessLevel = AccessLevel.READ
    ):
        self.event_id = event_id
        self.user_id = user_id
        self.access_level = quoted(access_level.value)
        self.created_time = "TIMESTAMP '%s'" % datetime.datetime.now()

    # Insert if unique, returns event_registration id
    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ", ".join(fields)
        values_str = ", ".join(values)
        sql = f"""WITH e AS(
                        INSERT INTO event_registrations ({fields_str})
                               VALUES ({values_str})
                        ON CONFLICT DO NOTHING
                        RETURNING id
                    )
                    SELECT * FROM e
                    UNION
                        SELECT id FROM event_registrations WHERE event_id={self.event_id} AND user_id={self.user_id};
                """

        return sql
