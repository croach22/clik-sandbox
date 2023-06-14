import datetime
from common import db
from collections import defaultdict
from pydantic import BaseModel


class FaceMatch:
    def __init__(self, user_id, face_id, photo_id, match_confidence, delivery_status=1):
        self.user_id = user_id
        self.face_id = quoted(face_id)
        self.photo_id = photo_id
        self.match_confidence = match_confidence
        self.delivery_status = delivery_status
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
        sql = """INSERT INTO face_matches (%s) VALUES(%s) RETURNING id;""" % (
            fields_str,
            values_str,
        )

        return sql


class FaceMatchOutput(BaseModel):
    id: int
    user_id: int
    event_id: int
    event_name: str


def unsent_matches_sql():
    return """SELECT fm.id, fm.user_id, e.id, e.name from face_matches fm
                INNER JOIN photos p on fm.photo_id = p.id
                INNER JOIN albums a on p.album_id = a.id
                INNER JOIN events e on a.event_id = e.id
                WHERE delivery_status = 1"""


def sent_matches_sql(user_id):
    return (
        """SELECT id FROM face_matches WHERE delivery_status != 1 AND face_matches.user_id = %s"""
        % user_id
    )


def user_phone_number_sql(user_id):
    return """SELECT phone_number FROM users WHERE id = %s""" % user_id


def update_matches_sql(match_id, deliver_status):
    return """UPDATE face_matches SET delivery_status = %s WHERE id = %s""" % (
        deliver_status,
        match_id,
    )


def get_user_to_unsent_matches(db_conn):
    sql = unsent_matches_sql()
    matches = db.execute_query_all(db_conn, sql)

    user_to_matches = defaultdict(list)
    for m in matches:
        m_id, user_id, event_id, event_name = m
        user_to_matches[user_id].append(
            FaceMatchOutput(
                id=m_id, user_id=user_id, event_id=event_id, event_name=event_name
            )
        )

    return user_to_matches


def get_phone_number(user_id, db_conn):
    sql = user_phone_number_sql(user_id)
    return db.execute_query(db_conn, sql)


def update_delivery_status(success_matches, fail_matches, db_conn):
    for s in success_matches:
        sql = update_matches_sql(s, 2)
        db.execute_query_no_fetch(db_conn, sql)

    for f in fail_matches:
        sql = update_matches_sql(f, 4)
        db.execute_query_no_fetch(db_conn, sql)


def has_sent_match(user_id, db_conn):
    sql = sent_matches_sql(user_id)
    res = db.execute_query_all(db_conn, sql)

    return len(res) > 0


def quoted(val):
    if val is None:
        return val
    else:
        return "'%s'" % val
