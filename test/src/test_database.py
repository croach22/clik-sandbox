import datetime
import unittest
import psycopg2
# from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String
import testing.postgresql

from common import db
from common.db import Query
from definitions import ROOT_DIR


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.postgresql = testing.postgresql.Postgresql()
        self.schema_file = open(f"{ROOT_DIR}/test/resources/schema.sql", "r")

        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute(self.schema_file.read())
        conn.close()

    def tearDown(self):
        self.schema_file.close()
        self.postgresql.stop()

    def get_conn(self):
        return psycopg2.connect(**self.postgresql.dsn())

    def run_sql(self, sql: str, fetch: bool = True):
        ret = None
        with self.get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql)
                if fetch:
                    ret = cursor.fetchall()
        conn.close()
        return ret

    def run_query(self, query: Query):
        return db.execute_sanitized_query(self.get_conn(), query)


if __name__ == '__main__':
    unittest.main()
