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

    s3 = boto3.client('s3')

    payload = json.loads(event.get("body"))
    user_id = payload.get("user_id")
    profile_image = payload.get("profile_image")

    return handle(db_conn, s3, profile_image, user_id)
