import json
import logging
from common.event_registration import get_registered_events
from common.database_models.user import select_by_sub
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

    sql = get_registered_events(user_id)
    event_registrations = db.execute_query_all(db_conn, sql)
    results = []
    for er in event_registrations:
        event_id, event_name, event_time, cover_photo_url, access_level = er
        results.append({'event_id': event_id,
                        'event_name': event_name,
                        'event_date': str(event_time.date()) if event_time else None,
                        'cover_photo_url': cover_photo_url,
                        'access_level': access_level})

    response = {'event_registrations': results}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
