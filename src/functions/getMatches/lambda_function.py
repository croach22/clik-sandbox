import json
import db_secret_manager
import db
import logging
from get_user_match_links import get_user_match_links

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Retrieving matches")
    body = json.loads(event.get("body"))
    user_id = int(body.get('user_id'))

    matches = get_user_match_links(user_id, db_conn)

    payload = {'match_links': matches}

    return {
        'statusCode': 200,
        'body': json.dumps(payload)
    }
