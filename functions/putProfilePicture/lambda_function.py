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

lambda_client = boto3.client('lambda')
rekognition_client = boto3.client('rekognition')
s3_client = boto3.client('s3')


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

    payload = json.loads(event.get("body"))
    profile_image = payload.get("profile_image")

    return handle(db_conn, lambda_client, rekognition_client, s3_client, sub, profile_image)
