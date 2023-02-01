import boto3
import json
from common import db_secret_manager
from common import db

import logging

from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    payload = json.loads(event.get("body"))
    s3 = boto3.client('s3')

    return handle(db_conn, s3, payload)
