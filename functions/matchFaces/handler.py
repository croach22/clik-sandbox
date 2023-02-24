import logging
from common import db
from common import rekognition

logger = logging.getLogger()
logger.setLevel(logging.INFO)

max_faces = 200

def handle(db_conn, photo_id, collection_id, bucket, s3_key):
    try:
        # _ = rekognition.index_faces(album_collection_id, bucket, s3_key, max_faces)
        resp = rekognition.index_faces(collection_id, bucket, s3_key, max_faces)
        face_records = resp['FaceRecords']
        logger.info("Found %s faces in %s" % (len(face_records), photo_id))
        for face_record in face_records:
            try:
                face_id = face_record['Face']['FaceId']
                rekognition.search_faces_by_album_face(collection_id, face_id, max_faces, db_conn, photo_id)
            except Exception as e:
                logger.error("Unable to search by album face for %s, %s" % (photo_id, e))
    except Exception as e:
        logger.error("Unable to add photo %s to album collection. %s" % (photo_id, e))