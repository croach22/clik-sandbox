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

bucket = 'clikprofileimages'
collection_id = 'profilecollection'


def lambda_handler(event, context):
    logger.info("Handling PUT profile picture request")

    s3 = boto3.client('s3')
    rekognition = boto3.client('rekognition')

    payload = json.loads(event.get("body"))
    user_id = payload.get("user_id")
    s3_key = '%s.png' % user_id
    profile_image = payload.get("profile_image")
    profile_image_f = io.BytesIO(base64.b64decode(profile_image))

    try:
        logger.info("Upload profile picture for %s" % user_id)
        s3.upload_fileobj(Fileobj=profile_image_f,
                          Bucket=bucket,
                          Key=s3_key)

        logger.info("Adding face to collection")
        response = rekognition.index_faces(CollectionId=collection_id,
                                           Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}},
                                           ExternalImageId=s3_key,
                                           MaxFaces=1,
                                           QualityFilter="AUTO",
                                           DetectionAttributes=['ALL'])

        logger.info('Results for ' + s3_key)
        face_records = response['FaceRecords']
        if len(face_records) != 1:
            logger.error("Not enough faces in image")
            return {
                'statusCode': 400,
                'body': json.dumps("Not enough faces in image")
            }

        face_id = face_records[0]['Face']['FaceId']

        user = User({'user_id': user_id, 'profile_photo_key': s3_key, 'profile_face_id': face_id})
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
        'body': json.dumps("Updated %s successful" % user_id)
    }
