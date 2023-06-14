import logging

from common import db

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class DatabaseModel:
    def table_name(self) -> str:
        pass

    def to_insert_query(self) -> db.Query:
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(val)
        fields_clause = ", ".join(fields)
        values_clause = ", ".join(["%s"] * len(fields))
        sql = """INSERT INTO {} ({}) VALUES({}) RETURNING id;""".format(
            self.table_name(), fields_clause, values_clause
        )

        return db.Query(query_str=sql, values=values)

    def to_update_query(self, _id: int) -> db.Query:
        set_clause = []
        values = []
        for key, value in vars(self).items():
            if value is not None and key != "created_time":
                set_clause.append("{} = %s".format(key))
                values.append(value)

        query = "UPDATE {} SET {} WHERE id = {} RETURNING id".format(
            self.table_name(), ", ".join(set_clause), _id
        )

        return db.Query(query_str=query, values=values)

    def select_from_id(self, db_conn, _id: int) -> bool:
        fields = vars(self).keys()
        fields_str = ", ".join(fields)
        sql = "SELECT {} FROM {} WHERE id = {}".format(
            fields_str, self.table_name(), _id
        )

        res = db.execute_query_all(db_conn, sql)
        if len(res) < 1:
            logger.warning("Unable to find event %s" % _id)
            return False
        values = res[0]
        for field, value in zip(fields, values):
            setattr(self, field, value)

        return True

    def to_dict(self) -> dict:
        return dict(vars(self))
