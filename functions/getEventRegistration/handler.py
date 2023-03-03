import json
import logging
from common.event_registration import get_event_registrations_for_user
from common.user import select_by_sub
from common import db

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, sub: str):
    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    if not user_id:
        logger.info("Missing user_id for sub")
        return {
            'statusCode': 403,
            'body': json.dumps("Failed to update object")
        }

    sql = get_event_registrations_for_user(user_id)
    event_registrations = db.execute_query_all(db_conn, sql)
    results = []
    for er in event_registrations:
        event_id, event_name = er
        results.append({'event_id': event_id, 'event_name': event_name})

    response = {'event_registrations': results}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
