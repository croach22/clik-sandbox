import json
from common import db_secret_manager
from common import db
from common.database_models.user import select_by_sub

import logging

from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Retrieving profile...")

    sub = None
    try:
        sub = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    except:
        logger.warning("Missing sub or JWT")

    if not sub:
        return {
            'statusCode': 401,
            'body': json.dumps({'message': 'Unauthorized'})
        }

    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)

    return handle(db_conn, user_id)
