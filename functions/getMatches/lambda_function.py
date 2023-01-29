import json
import common.db_secret_manager as db_secret_manager
import common.db as db
import logging
from common.get_user_match_links import get_user_match_links, get_user_metadata, update_delivery_status

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Retrieving matches")
    user_id = event["queryStringParameters"]['user_id']

    matches = get_user_match_links(user_id, db_conn)
    first_name, last_name = get_user_metadata(user_id, db_conn)

    payload = {'match_links': matches,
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
