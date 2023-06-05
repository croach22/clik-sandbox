import json
import logging
from common import db, db_secret_manager

from user_model import UserModel
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Updating user...")
    payload = json.loads(event.get("body"))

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
    else:
        payload["sub"] = sub

    user_model = UserModel(**payload)

    return handle(db_conn, user_model)
