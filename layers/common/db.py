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


# Fetches single value from single row and returns that value
def execute_query(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    ret = cur.fetchone()
    if ret:
        ret = ret[0]
    conn.commit()
    cur.close()

    return ret

# No fetch done as there are no results for these queries, think writes
def execute_query_no_fetch(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    conn.commit()
    cur.close()

# Fetch all results
def execute_query_all(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    ret = cur.fetchall()
    conn.commit()
    cur.close()

    return ret
