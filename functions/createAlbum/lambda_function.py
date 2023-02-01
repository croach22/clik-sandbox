import common.db_secret_manager as db_secret_manager
import common.db as db
import boto3
import json
import logging
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

s3 = boto3.client('s3')


def lambda_handler(event, context):
    logger.info("Creating album...")
    payload = json.loads(event.get("body"))

    return handle(db_conn, s3, payload.get("name"), payload.get("event_id"))
