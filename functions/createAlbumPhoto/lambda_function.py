import json
import psycopg2
import db_secret_manager
import boto3
import db
import rekognition
from photo import Photo
import logging
import base64
import io

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

album_bucket_prefix = 'album'
profile_collection_id = 'profilecollection'
album_collection_id = 'albumphotocollection'
max_faces = 100


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    photo = Photo(json.loads(event.get("body")))

    sql = photo.to_insert_string()
    try:
        photo_id = db.execute_query(db_conn, sql)
    except (Exception, psycopg2.DatabaseError) as error:
        logger.info("Unable to create photo, e=%s" % error)
        db_conn.rollback()
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album photo')
        }

    s3 = boto3.client('s3')

    payload = json.loads(event.get("body"))
    s3_key = '%s.png' % photo_id
    image = payload.get("image")
    image_f = io.BytesIO(base64.b64decode(image))
    bucket = album_bucket_prefix + str(photo.album_id)

    try:
        logger.info("Upload photo %s for album %s" % (s3_key, photo.album_id))
        s3.upload_fileobj(Fileobj=image_f,
                          Bucket=bucket,
                          Key=s3_key)

    except Exception as e:
        logger.info("Unable to upload photo, e=%s" % e)
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to upload photo %s" % e)
        }

    try:
        _ = rekognition.index_faces(album_collection_id, bucket, s3_key, max_faces)
        resp = rekognition.index_faces(profile_collection_id, bucket, s3_key, max_faces)
        face_records = resp['FaceRecords']
        logger.info("Found %s faces in %s" % (len(face_records), photo_id))
        for face_record in face_records:
            try:
                face_id = face_record['Face']['FaceId']
                rekognition.search_faces_by_album_face(profile_collection_id, face_id, max_faces, db_conn, photo_id)
            except Exception as e:
                logger.error("Unable to search by album face for %s, %s" % (photo_id, e))
    except Exception as e:
        logger.error("Unable to add photo %s to album collection. %s" % (photo_id, e))

    response = {'photo_id': photo_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
