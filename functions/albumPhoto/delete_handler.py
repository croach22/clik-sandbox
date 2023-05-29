import json
import logging

from common import db
from common.utils.s3_utils import build_s3_album_key

logger = logging.getLogger()
logger.setLevel(logging.INFO)

album_bucket = 'albumphotos'

def delete_sql_query(photo_id: int) -> db.Query:
    sql_str = "DELETE FROM photos WHERE id = %s RETURNING id"
    return db.Query(query_str=sql_str, values=[photo_id])


def handle(db_conn, s3_client, album_id: int, photo_id: int):
    s3_key = build_s3_album_key(album_id, photo_id)
    try:
        logger.info("Deleting photo %s from album %s" % (photo_id, album_id))
        s3_client.delete_object(Bucket=album_bucket, Key=s3_key)
    except Exception as e:
        logger.info("Unable to upload photo %s, e=%s" % (s3_key, e))
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to upload photo %s" % e)
        }

    query = delete_sql_query(photo_id)
    found = db.execute_sanitized_query(db_conn, query, fetch=db.FetchMethod.ONE)

    if not found:
        return {
            'statusCode': 204,
            'body': "No content"
        }

    return {
        'statusCode': 200,
        'body': "Photo deleted"
    }

