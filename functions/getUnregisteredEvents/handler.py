import json
import logging
from common import db
from common.event_registration import get_non_registered_events
from common.database_models.user import select_by_sub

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

    sql = get_non_registered_events(user_id)
    events = db.execute_query_all(db_conn, sql)
    results = []
    for e in events:
        event_id, event_name, event_time, cover_photo_url = e
        results.append({'event_id': event_id,
                        'event_name': event_name,
                        'event_date': event_time.date(),
                        'cover_photo_url': cover_photo_url})

    response = {'events': results}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
