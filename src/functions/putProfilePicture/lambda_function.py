import json
import boto3
import logging
import base64
import io
import db
import rekognition
import db_secret_manager
from user import User

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

bucket = 'clikprofileimages'
profile_collection_id = 'profilecollection'
album_collection_id = 'albumphotocollection'
max_faces = 100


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
        s3.upload_fileobj(Fileobj=profile_image_f,
                          Bucket=bucket,
                          Key=s3_key)

        logger.info("Adding face to collection")
        response = rekognition.index_faces(profile_collection_id, bucket, s3_key, 1)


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

        _ = db.execute_query(db_conn, sql)

    except Exception as e:
        logger.info("Unable to update user, e=%s" % e)
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to update object %s" % e)
        }

    try:
        _ = rekognition.search_faces_by_profile(album_collection_id, bucket, s3_key, max_faces, db_conn, user_id)
    except Exception as e:
        logger.error("Unable to search album collection for user. %s" % (user_id, e))

    return {
        'statusCode': 200,
        'body': json.dumps("Update %s successful" % user_id)
    }
