import json
import logging
from common import db
from common.database_models.user import select_by_sub
from common.user_match_links import get_user_match_links, get_user_metadata, update_delivery_status

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def handle(db_conn, sub: str, event_id: int):
    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    matches, first_name, last_name = (None, None, None)
    if user_id:
        matches = get_user_match_links(user_id, event_id, db_conn)
        first_name, last_name = get_user_metadata(user_id, db_conn)
    else:
        logger.info("Missing user_id for sub")
        return {
            'statusCode': 403,
            'body': json.dumps("Failed to update object")
        }

    payload = {'match_links': [*set(matches)],
               'user_metadata': {
                   'first_name': first_name,
                   'last_name': last_name
               }
               }

    update_delivery_status(user_id, db_conn)

    return {
        'statusCode': 200,
        'body': json.dumps(payload)
    }
