import json
import boto3
import psycopg2
import logging
import sys
import base64
import io
import db_secret_manager
from user import User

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
except Exception as e:
    logger.error("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    logger.error(e)
    sys.exit()


def lambda_handler(event, context):
    logger.info("Handling PUT profile picture request")

    s3 = boto3.client('s3')

    payload = json.loads(event.get("body"))
    user_id = payload.get("user_id")
    s3_key = '%s.png' % user_id
    profile_image = payload.get("profile_image")
    profile_image_f = io.BytesIO(base64.b64decode(profile_image))

    try:
        logger.info("Upload profile picture for %s" % user_id)
        s3.upload_fileobj(Fileobj=profile_image_f, \
                          Bucket='clikprofileimages', \
                          Key=s3_key)

        user = User({'user_id': user_id, 'profile_photo_url': s3_key})
        sql = user.to_update_string()

        cur = conn.cursor()
        cur.execute(sql)
        user_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
    except Exception as e:
        logger.info("Unable to update user, e=%s" % e)
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to update object %s" % e)
        }

    return {
        'statusCode': 200,
        'body': json.dumps("Call was successful")
    }