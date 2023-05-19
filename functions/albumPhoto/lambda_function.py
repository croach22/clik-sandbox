import boto3
import json
from common import db_secret_manager, errors
from common import db
from common.authorizers import authorization_handler
from common.authorizers.event_edit_authorizer import AlbumEditAuthorizer
from common.authorizers.host_authorizer import HostAuthorizer
from common.user import select_by_sub

import logging

from typing import Tuple

from delete_handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

s3_client = boto3.client('s3')


# TODO:: Add create album photo to this function
def lambda_handler(event, context):
    sub, cognito_groups = None, None
    try:
        sub = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
        cognito_groups = event["requestContext"]["authorizer"]["jwt"]["claims"]["cognito:groups"]
    except:
        logger.warning("Missing sub or JWT")

    if not sub:
        return errors.UNAUTHORIZED

    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)

    http_method = event['requestContext']['http']['method']
    logger.info("%s album photo" % http_method)
    if http_method == "DELETE":
        url = event["queryStringParameters"]['url']
        album_id, photo_id = parse_s3_url(url)
        # TODO
        # 2) Write delete handler logic
        # 3) Test
        if authorization_handler.handle([HostAuthorizer(cognito_groups), AlbumEditAuthorizer(db_conn, album_id, sub)]):
            return handle(db_conn, s3_client, album_id, photo_id)
        else:
            return errors.UNAUTHORIZED
    else:
        return {
            'statusCode': 400,
            'body': 'Unsupported HTTP method.'
        }


def parse_s3_url(url: str) -> Tuple[int, int]:
    """
    Example: https://album1.s3.amazonaws.com/2.png
      album_id=1
      photo_id=2
    Note: Subject to change if we move to a 1 bucket model
    Returns: tuple of album_id, photo_id
    """
    parts = url.split("/")
    photo_id = int(parts[-1].removesuffix(".png"))
    album_id = int(parts[-2].removeprefix("album").removesuffix(".s3.amazonaws.com"))

    return album_id, photo_id
