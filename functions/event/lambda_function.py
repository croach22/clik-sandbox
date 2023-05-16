import json
import logging

import boto3

import common.db as db
import common.db_secret_manager as db_secret_manager
import delete_handler
import get_handler
import post_handler
import put_handler

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

lambda_client = boto3.client('lambda')
s3_client = boto3.client('s3')


def lambda_handler(event, context):
    logger.info("Event endpoint")
    logger.info(event)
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

    http_method = event['requestContext']['http']['method']
    logger.info("%s events" % http_method)
    if http_method == "GET":
        event_id = event["queryStringParameters"]['event_id']
        return get_handler.handle(db_conn, event_id)
    elif http_method == "POST":
        payload = json.loads(event.get("body"))
        return post_handler.handle(db_conn, s3_client, lambda_client, sub, payload)
    elif http_method == "PUT":
        payload = json.loads(event.get("body"))
        return put_handler.handle(db_conn, s3_client, sub, payload)
    elif http_method == "DELETE":
        event_id = event["queryStringParameters"]['event_id']
        return delete_handler.handle(db_conn, event_id)
    else:
        return {
            'statusCode': 400,
            'body': 'Unsupported HTTP method.'
        }
