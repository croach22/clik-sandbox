import json
import logging

from common.access_level import AccessLevel
from common.event_registration import EventRegistration
from common.database_models.user import select_by_sub
from common import db

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, sub: str, event_id: int, access_level: AccessLevel):
    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    if not user_id:
        logger.info("Missing user_id for sub")
        return {
            'statusCode': 403,
            'body': json.dumps("Failed to update object")
        }

    event_registration = EventRegistration(event_id, user_id, access_level)
    sql = event_registration.to_insert_string()
    event_registration_id = db.execute_query(db_conn, sql)

    response = {'event_registration_id': event_registration_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
