import json
import psycopg2
import sys
import db_secret_manager
import boto3
from photo import Photo
from face_match import FaceMatch
import logging
import base64
import io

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
    logger.info("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    logger.info(e)
    sys.exit()

album_bucket_prefix = 'album'
collection_id = 'profilecollection'
max_faces = 5
threshold = 70


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    photo = Photo(json.loads(event.get("body")))

    sql = photo.to_insert_string()
    try:
        cur = conn.cursor()
        cur.execute(sql)
        photo_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        logger.info("Unable to create photo, e=%s" % error)
        conn.rollback()
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album photo')
        }

    s3 = boto3.client('s3')
    rekognition = boto3.client('rekognition')

    payload = json.loads(event.get("body"))
    s3_key = '%s.png' % photo_id
    image = payload.get("image")
    image_f = io.BytesIO(base64.b64decode(image))

    bucket = album_bucket_prefix + str(photo.album_id)

    try:
        logger.info("Upload photo for album %s" % photo.album_id)
        s3.upload_fileobj(Fileobj=image_f,
                          Bucket=bucket,
                          Key=s3_key)

        logger.info("Searching faces")
        response = rekognition.search_faces_by_image(CollectionId=collection_id,
                                                     Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}},
                                                     FaceMatchThreshold=threshold,
                                                     MaxFaces=max_faces)

        face_matches = response['FaceMatches']
        print('Found %s face matches' % len(face_matches))
        for match in face_matches:
            face_id = match['Face']['FaceId']
            match_confidence = match['Similarity']

            logger.info("Got match for %s with score of %s" % (face_id, match_confidence))

            face_match = FaceMatch(face_id, photo_id, match_confidence)
            cur = conn.cursor()
            cur.execute(face_match.to_insert_string())
            face_match_id = cur.fetchone()[0]
            conn.commit()
            cur.close()

    except Exception as e:
        logger.info("Unable to upload photo, e=%s" % e)
        return {
            'statusCode': 500,
            'body': json.dumps("Failed to upload photo %s" % e)
        }

    response = {'photo_id': photo_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
