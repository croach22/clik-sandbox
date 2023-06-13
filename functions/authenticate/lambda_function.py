import boto3
import json
import logging
import os
from common import db, db_secret_manager
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

user_pool_client_id = os.environ["COGNITO_CLIENT_ID"]
cognito_client = boto3.client("cognito-idp")


def lambda_handler(event, context):
    logger.info("Authenticating...")
    payload = json.loads(event.get("body"))
    phone_number = payload.get("phone_number")

    return handle(db_conn, cognito_client, user_pool_client_id, phone_number)
