import json
import psycopg2
import sys
import db_secret_manager
import boto3
from album import Album
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()

try:
    logger.info("CONNECTING")
    conn = psycopg2.connect(
        host=db_config.host,
        database=db_config.db_name,
        user=db_config.username,
        password=db_config.password,
    )
    conn.autocommit = True
except Exception as e:
    logger.info("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    logger.info(e)
    sys.exit()

album_bucket_prefix = "album"


def lambda_handler(event, context):
    logger.info("Creating album...")
    album = Album(json.loads(event.get("body")))

    sql = album.to_insert_string()
    try:
        cur = conn.cursor()
        cur.execute(sql)
        album_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        logger.info("Unable to create album, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    s3 = boto3.client('s3')
    bucket_key = album_bucket_prefix + str(album_id)
    s3.create_bucket(Bucket=bucket_key)

    response = {'album_id': album_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
