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

lambda_client = boto3.client('lambda')
s3_client = boto3.client('s3')


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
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

    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    payload['user_id'] = user_id

    return handle(db_conn, lambda_client, s3_client, payload)
