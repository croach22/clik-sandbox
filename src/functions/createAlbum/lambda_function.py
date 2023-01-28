import json
import common.db_secret_manager as db_secret_manager
import common.db as db
import boto3
from common.album import Album
from common.s3_bucket import public_read_policy
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

s3 = boto3.client('s3')

album_bucket_prefix = "album"


def lambda_handler(event, context):
    logger.info("Creating album...")
    payload = event.get("body")

    return handle(db_conn, s3, payload.get("name"), payload.get("event_id"))


def handle(conn, s3_client, name: str, event_id: str):
    album = Album(name, event_id)

    sql = album.to_insert_string()
    try:
        album_id = db.execute_query(conn, sql)
    except Exception as error:
        logger.info("Unable to create album, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    bucket_key = album_bucket_prefix + str(album_id)
    s3_client.create_bucket(Bucket=bucket_key)
    s3_client.put_bucket_policy(Bucket=bucket_key, Policy=public_read_policy(bucket_key))

    response = {'album_id': album_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
