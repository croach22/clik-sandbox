import json
import logging

import boto3

import common.db as db
import common.db_secret_manager as db_secret_manager
import common.errors as errors
from common.authorizers import authorization_handler
from common.authorizers.event_edit_authorizer import EventEditAuthorizer
from common.authorizers.host_authorizer import HostAuthorizer

import delete_handler
import get_handler
import post_handler
import put_handler

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

lambda_client = boto3.client("lambda")
s3_client = boto3.client("s3")


def lambda_handler(event, context):
    logger.info("Event endpoint")

    sub, cognito_groups = None, None
    try:
        sub = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
        cognito_groups = event["requestContext"]["authorizer"]["jwt"]["claims"][
            "cognito:groups"
        ]
    except:
        logger.warning("Missing sub or cognito groups")

    if not sub:
        return errors.UNAUTHORIZED

    http_method = event["requestContext"]["http"]["method"]
    logger.info("%s events" % http_method)
    if http_method == "GET":
        event_id = event["queryStringParameters"]["event_id"]
        if authorization_handler.handle(
            [
                HostAuthorizer(cognito_groups),
                EventEditAuthorizer(db_conn, event_id, sub),
            ]
        ):
            return get_handler.handle(db_conn, event_id)
        else:
            return errors.UNAUTHORIZED
    elif http_method == "POST":
        payload = json.loads(event.get("body"))
        if authorization_handler.handle([HostAuthorizer(cognito_groups)]):
            return post_handler.handle(db_conn, s3_client, lambda_client, sub, payload)
        else:
            return errors.UNAUTHORIZED
    elif http_method == "PUT":
        payload = json.loads(event.get("body"))
        event_id = payload.get("event_id")
        if authorization_handler.handle(
            [
                HostAuthorizer(cognito_groups),
                EventEditAuthorizer(db_conn, event_id, sub),
            ]
        ):
            return put_handler.handle(db_conn, s3_client, sub, payload)
        else:
            return errors.UNAUTHORIZED
    elif http_method == "DELETE":
        event_id = event["queryStringParameters"]["event_id"]
        if authorization_handler.handle(
            [
                HostAuthorizer(cognito_groups),
                EventEditAuthorizer(db_conn, event_id, sub),
            ]
        ):
            return delete_handler.handle(db_conn, event_id)
        else:
            return errors.UNAUTHORIZED
    else:
        return {"statusCode": 400, "body": "Unsupported HTTP method."}
