from datetime import datetime
import json
import logging
import common.db as db
from common.event import Event

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def delete_sql_query(event_id: int) -> db.Query:
    sql_str = "DELETE FROM events WHERE id = %s RETURNING id"
    return db.Query(query_str=sql_str, values=[event_id])


def handle(db_conn, event_id: int):
    query = delete_sql_query(event_id)
    found = db.execute_sanitized_query(db_conn, query, fetch=db.FetchMethod.ONE)

    if not found:
        return {
            'statusCode': 204,
            'body': "No content"
        }

    return {
        'statusCode': 200,
        'body': "Event deleted"
    }
