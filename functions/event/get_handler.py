from datetime import datetime
import json
import logging
from common import db
from common.event import Event
from common.user import select_by_sub

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, sub: str, event_id: int):
    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    if not user_id:
        logger.info("Missing user_id for sub")
        return {
            'statusCode': 403,
            'body': json.dumps("Failed to update object")
        }

    event = Event()
    found = event.select_from_id(db_conn, event_id)

    if not found:
        return {
            'statusCode': 404,
            'body': "Unable to find event"
        }

    response = {'event': event.to_dict()}

    def datetime_serializer(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()

    return {
        'statusCode': 200,
        'body': json.dumps(response, default=datetime_serializer)
    }
