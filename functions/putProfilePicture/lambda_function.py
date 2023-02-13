import json
import boto3
import logging
from common import db
from common import db_secret_manager
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Handling PUT profile picture request")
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

    s3 = boto3.client('s3')

    payload = json.loads(event.get("body"))
    profile_image = payload.get("profile_image")

    return handle(db_conn, s3, sub, profile_image)
