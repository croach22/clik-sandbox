import boto3
import json
from common import db_secret_manager
from common import db
from common.user import select_by_sub

import logging

from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    payload = json.loads(event.get("body"))
    photo_id = payload.get("photo_id")
    collection_id = payload.get("collection_id")
    bucket = payload.get("bucket")
    s3_key = payload.get("s3_key")


    return handle(db_conn, photo_id, collection_id, bucket, s3_key)
