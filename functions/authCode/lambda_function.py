import boto3
import json
import logging
import os
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

user_pool_id = os.environ["USER_POOL_ID"]
user_pool_client_id = os.environ["COGNITO_CLIENT_ID"]
cognito_client = boto3.client("cognito-idp")


def lambda_handler(event, context):
    logger.info("Handling auth code...")
    payload = json.loads(event.get("body"))
    session = payload.get("session")
    phone_number = payload.get("phone_number")
    auth_code = payload.get("auth_code")

    return handle(
        cognito_client,
        user_pool_id,
        user_pool_client_id,
        session,
        phone_number,
        auth_code,
    )
