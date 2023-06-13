import sys
import logging
import psycopg2

from pydantic import BaseModel

from enum import Enum

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class Query(BaseModel):
    query_str: str
    values: tuple


class FetchMethod(Enum):
    ONE = "one"
    ALL = "all"
    NONE = "none"


def get_conn(db_config):
    try:
        logger.info("CONNECTING")
        conn = psycopg2.connect(
            host=db_config.host,
            database=db_config.db_name,
            user=db_config.username,
            password=db_config.password,
        )
        conn.autocommit = True
        return conn
    except Exception as e:
        logger.info(
            "ERROR: Unexpected error: Could not connect to Postgresql instance."
        )
        logger.info(e)
        sys.exit()


# Fetches single value from single row and returns that value
def execute_query(conn, query_str: str):
    cur = conn.cursor()
    cur.execute(query_str)
    ret = cur.fetchone()
    if ret:
        ret = ret[0]
    conn.commit()
    cur.close()

    return ret


# No fetch done as there are no results for these queries, think writes
def execute_query_no_fetch(conn, query_str: str):
    cur = conn.cursor()
    cur.execute(query_str)
    conn.commit()
    cur.close()


# Fetch all results
def execute_query_all(conn, query_str: str):
    cur = conn.cursor()
    cur.execute(query_str)
    ret = cur.fetchall()
    conn.commit()
    cur.close()

    return ret


# Fetch results with sanitized values
def execute_sanitized_query(conn, query: Query, fetch: FetchMethod = FetchMethod.ALL):
    ret = None

    cur = conn.cursor()
    cur.execute(query.query_str, query.values)
    if fetch == FetchMethod.ONE:
        ret = cur.fetchone()
        if ret:
            ret = ret[0]
    elif fetch == FetchMethod.ALL:
        ret = cur.fetchall()
    elif fetch == FetchMethod.NONE:
        pass
    conn.commit()
    cur.close()

    return ret
