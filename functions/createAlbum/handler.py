import json
import logging
from common.album import Album
from common.s3_bucket import public_read_policy
import common.db as db

logger = logging.getLogger()
logger.setLevel(logging.INFO)

album_bucket_prefix = "album"


def handle(conn, s3_client, name: str, event_id: int):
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
