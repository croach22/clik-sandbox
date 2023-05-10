import boto3
import json
import logging

import common.db_secret_manager as db_secret_manager
import common.db as db
from functions.events import get_handler, post_handler

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

lambda_client = boto3.client('lambda')
s3_client = boto3.client('s3')

def lambda_handler(event, context):
    logger.info("Retrieving events")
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

    http_method = event["httpMethod"]
    if http_method == "GET":
        event_id = event["queryStringParameters"]['event_id']
        return get_handler.handle(db_conn, sub, event_id)
    elif http_method == "POST":
        payload = json.loads(event.get("body"))
        return post_handler.handle(db_conn, s3_client, lambda_client, sub, payload)
    elif http_method == "PUT":
        return {
            'statusCode': 400,
            'body': 'Unsupported HTTP method.'
        }
    elif http_method == "DELETE":
        return {
            'statusCode': 400,
            'body': 'Unsupported HTTP method.'
        }
    else:
        return {
            'statusCode': 400,
            'body': 'Unsupported HTTP method.'
        }
