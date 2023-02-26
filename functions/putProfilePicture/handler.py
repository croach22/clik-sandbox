import json
import logging
import base64
import io
from common.user import User, select_by_sub
from common import db, rekognition

logger = logging.getLogger()
logger.setLevel(logging.INFO)

bucket = 'clikprofileimages'
profile_collection_id = 'profilecollection'
match_faces_function = 'arn:aws:lambda:us-east-1:193679380071:function:matchFaces'
max_faces = 200


def handle(db_conn, lambda_client, s3_client, sub: str, profile_image: str):
    sql = select_by_sub(sub)
    user_id = db.execute_query(db_conn, sql)
    if not user_id:
        logger.info("Missing user_id for sub")
        return {
            'statusCode': 403,
            'body': json.dumps("Failed to update object")
        }

    profile_image_f = io.BytesIO(base64.b64decode(profile_image))
    s3_key = '%s.png' % user_id

    try:
        logger.info("Upload profile picture for %s" % user_id)
        s3_client.upload_fileobj(Fileobj=profile_image_f,
                                 Bucket=bucket,
                                 Key=s3_key)

        logger.info("Adding face to collection")
        response = rekognition.index_faces(profile_collection_id, bucket, s3_key, 1)

        logger.info('Results for ' + s3_key)
        face_records = response['FaceRecords']

        response = rekognition.detect_faces(Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}})
        face_records = response['FaceDetails']
        if len(face_records) != 1:
            logger.error("Not enough faces in image")
            return {
                'statusCode': 400,
                'body': json.dumps("Not enough faces in image")
            }

        match_face_payload = {'user_id': user_id,
                              'collection_id': profile_collection_id,
                              'bucket': bucket,
                              's3_key': s3_key,
                              'max_faces': max_faces}

        lambda_client.invoke(
            FunctionName=match_faces_function,
            InvocationType='Event',
            Payload=json.dumps(match_face_payload)
        )

        face_id = face_records[0]['Face']['FaceId']

        user = User({'user_id': user_id, 'profile_photo_key': s3_key, 'profile_face_id': face_id})
        sql = user.to_update_profile_photo_string()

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
