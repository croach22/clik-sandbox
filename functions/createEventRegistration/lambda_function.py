import json
from common import db, db_secret_manager
import logging

from common.access_level import AccessLevel
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating event registration...")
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

    payload = json.loads(event.get("body"))
    event_id = payload.get("event_id")
    access_level = AccessLevel(payload.get("access_level") or "read")

    return handle(db_conn, sub, event_id, access_level)
