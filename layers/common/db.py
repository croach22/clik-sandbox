import sys
import logging
import psycopg2

logger = logging.getLogger()
logger.setLevel(logging.INFO)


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
        logger.info("ERROR: Unexpected error: Could not connect to Postgresql instance.")
        logger.info(e)
        sys.exit()


def execute_query(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    ret = cur.fetchone()
    if ret:
        ret = ret[0]
    conn.commit()
    cur.close()

    return ret


def execute_query_no_fetch(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    conn.commit()
    cur.close()

def execute_query_all(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    ret = cur.fetchall()
    conn.commit()
    cur.close()

    return ret
