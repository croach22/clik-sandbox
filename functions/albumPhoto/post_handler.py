import base64
import io
import json
import logging
from common.database_models.album import get_album_id_for_event
from common.photo import Photo
from common import db
from common.utils.s3_utils import build_s3_album_key, ALBUM_BUCKET

logger = logging.getLogger()
logger.setLevel(logging.INFO)

profile_collection_id = 'profilecollection'
match_faces_function = 'arn:aws:lambda:us-east-1:193679380071:function:matchFaces'
max_faces = 200


def handle(db_conn, lambda_client, s3_client, payload: dict):
    event_id = payload.get('event_id')
    if event_id and not payload.get('album_id'):
        sql = get_album_id_for_event(event_id)
        album_id = db.execute_query(db_conn, sql)
        payload['album_id'] = album_id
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

    s3_key = build_s3_album_key(photo.album_id, photo_id)
    image = payload.get("image")
    image_f = io.BytesIO(base64.b64decode(image))

    try:
        logger.info("Upload photo %s for album %s" % (s3_key, photo.album_id))
        s3_client.upload_fileobj(Fileobj=image_f,
                                 Bucket=ALBUM_BUCKET,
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

    # TODO:: Fix this up, hack to support old and new paths in externalImageID
    # Profile pictures: profilepicturecollection:{user_id}.png
    # Old Album photos: album{album_id}:{photo_id}.png
    # New album photos: clikablumphotos:{photo_id}.png
    external_image_id = str(photo_id) + '.png'
    match_face_payload = {'photo_id': photo_id,
                          'collection_id': profile_collection_id,
                          'bucket': ALBUM_BUCKET,
                          's3_key': s3_key,
                          'max_index_faces': max_faces,
                          'max_search_faces': max_faces,
                          'external_image_id': external_image_id}

    lambda_client.invoke(
        FunctionName=match_faces_function,
        InvocationType='Event',
        Payload=json.dumps(match_face_payload)
    )

    response = {'photo_id': photo_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
