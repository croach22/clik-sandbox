import base64
import io
import json
import logging
from common import rekognition
from common.photo import Photo
from common import db

logger = logging.getLogger()
logger.setLevel(logging.INFO)

album_bucket_prefix = 'album'
profile_collection_id = 'profilecollection'
album_collection_id = 'albumphotocollection'
max_faces = 200


def handle(db_conn, s3_client, payload: dict):
    photo = Photo(payload)

    sql = photo.to_insert_string()
    try:
        photo_id = db.execute_query(db_conn, sql)
    except Exception as error:
        logger.info("Unable to create photo, e=%s" % error)
        db_conn.rollback()
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album photo')
        }

    s3_key = '%s.png' % photo_id
    image = payload.get("image")
    image_f = io.BytesIO(base64.b64decode(image))
    bucket = album_bucket_prefix + str(photo.album_id)

    try:
        logger.info("Upload photo %s for album %s" % (s3_key, photo.album_id))
        s3_client.upload_fileobj(Fileobj=image_f,
                                 Bucket=bucket,
                                 Key=s3_key)

    except Exception as e:
        logger.info("Unable to upload photo %s, e=%s" % (s3_key, e))
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to upload photo %s" % e)
        }

    if payload.get('skip_matching'):
        logger.info("Skipped matching for %s" % s3_key)
        return {
            'statusCode': 200,
            'body': json.dumps({'photo_id': photo_id})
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
