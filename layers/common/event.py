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

    table_name = 'events'

    def __init__(self, dict_in=None):
        if dict_in is None:
            dict_in = {}
        self.id = dict_in.get('event_id')
        self.name = dict_in.get('name')
        self.type = dict_in.get('type')
        self.cover_photo_url = dict_in.get('cover_photo_url')
        self.displayable = bool(dict_in.get('displayable') if dict_in.get('displayable') is not None else True)
        self.created_time = datetime.datetime.now()
        self.event_time = dict_in.get('event_time') or datetime.datetime.now()

    def to_insert_query(self) -> db.Query:
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(val)
        fields_clause = ', '.join(fields)
        values_clause = ', '.join(['%s'] * len(fields))
        sql = """INSERT INTO {} ({}) VALUES({}) RETURNING id;""".format(self.table_name, fields_clause, values_clause)

        return db.Query(query_str=sql, values=values)

    def to_update_query(self) -> db.Query:
        set_clause = []
        values = []
        for key, value in vars(self).items():
            if value is not None:
                set_clause.append("{} = %s".format(key))
                values.append(value)

        query = "UPDATE {} SET {} WHERE id = {} RETURNING id".format(
            self.table_name, ', '.join(set_clause), self.id
        )

        return db.Query(query_str=query, values=values)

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
