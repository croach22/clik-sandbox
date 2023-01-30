import common.db_secret_manager as db_secret_manager
import common.db as db
import logging
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Retrieving matches")
    user_id = event["queryStringParameters"]['user_id']

    return handle(db_conn, user_id)
