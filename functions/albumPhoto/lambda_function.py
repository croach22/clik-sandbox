import boto3
import json
import logging

from common import db_secret_manager, errors
from common import db
from common.authorizers import authorization_handler
from common.authorizers.album_edit_authorizer import AlbumEditAuthorizer
from common.authorizers.host_authorizer import HostAuthorizer
from common.database_models.user import select_by_sub

from util import parse_s3_url

import post_handler
import delete_handler

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

lambda_client = boto3.client("lambda")
s3_client = boto3.client("s3")


def lambda_handler(event, context):
    sub, cognito_groups = None, None
    try:
        sub = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
        cognito_groups = event["requestContext"]["authorizer"]["jwt"]["claims"][
            "cognito:groups"
        ]
    except:
        logger.warning("Missing sub or JWT")

    if not sub:
        return errors.UNAUTHORIZED

    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)

    http_method = event["requestContext"]["http"]["method"]
    logger.info("%s album photo" % http_method)
    if http_method == "POST":
        payload = json.loads(event.get("body"))
        payload["user_id"] = user_id
        return post_handler.handle(db_conn, lambda_client, s3_client, payload)
    elif http_method == "DELETE":
        url = event["queryStringParameters"]["url"]
        album_id, photo_id = parse_s3_url(url)
        if authorization_handler.handle(
            [
                HostAuthorizer(cognito_groups),
                AlbumEditAuthorizer(db_conn, album_id, sub),
            ]
        ):
            return delete_handler.handle(db_conn, s3_client, album_id, photo_id)
        else:
            return errors.UNAUTHORIZED
    else:
        return {"statusCode": 400, "body": "Unsupported HTTP method."}
