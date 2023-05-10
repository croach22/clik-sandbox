import datetime
import logging

from common import db

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val


class Event:

    def __init__(self, dict_in=None):
        if dict_in is None:
            dict_in = {}
        self.id = dict_in.get('event_id')
        self.name = quoted(dict_in.get('name'))
        self.type = quoted(dict_in.get('type'))
        self.cover_photo_url = quoted(dict_in.get('cover_photo_url'))
        self.displayable = bool(dict_in.get('displayable') if dict_in.get('displayable') is not None else True)
        self.created_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()
        self.event_time = 'TIMESTAMP \'%s\'' % (dict_in.get('event_time') or datetime.datetime.now())

    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ', '.join(fields)
        values_str = ', '.join(values)
        sql = """INSERT INTO events (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)

        return sql

    def select_from_id(self, db_conn, event_id: int) -> bool:
        fields = vars(self).keys()
        fields_str = ', '.join(fields)
        sql = """SELECT %s FROM events WHERE id = %s""" % (fields_str, event_id)

        res = db.execute_query_all(db_conn, sql)
        if len(res) < 1:
            logger.warning("Unable to find event %s" % event_id)
            return False
        values = res[0]
        for field, value in zip(fields, values):
            setattr(self, field, value)

        return True

    def to_dict(self) -> dict:
        return dict(vars(self))
