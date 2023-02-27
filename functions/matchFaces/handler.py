import logging
from typing import Optional

from common import db, rekognition
from common.user import User

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def search_by_photo(db_conn,
                    photo_id: int,
                    collection_id: str,
                    max_search_faces: int,
                    face_records: dict):
    for face_record in face_records:
        try:
            face_id = face_record['Face']['FaceId']
            rekognition.search_faces_by_album_face(collection_id, face_id, max_search_faces, db_conn, photo_id)
        except Exception as e:
            logger.error("Unable to search by album face for %s, %s" % (photo_id, e))


def search_by_profile(db_conn,
                      user_id: int,
                      s3_key: str,
                      collection_id: str,
                      max_search_faces: int,
                      face_records: dict):
    if len(face_records) > 1:
        # Unexpected behavior at this time
        logger.warning("Searching multiple profiles for %s" % user_id)

    for face_record in face_records:
        try:
            face_id = face_record['Face']['FaceId']
            rekognition.search_faces_by_profile(collection_id, face_id, max_search_faces, db_conn, user_id)

            user = User({'user_id': user_id, 'profile_photo_key': s3_key, 'profile_face_id': face_id})
            sql = user.to_update_profile_photo_string()

            _ = db.execute_query(db_conn, sql)
        except Exception as e:
            logger.error("Unable to search album collection for user. %s, %s" % (user_id, e))


def handle(db_conn,
           photo_id: Optional[int],
           user_id: Optional[int],
           collection_id: str,
           bucket: str,
           s3_key: str,
           max_index_faces: int,
           max_search_faces: int):
    try:
        resp = rekognition.index_faces(collection_id, bucket, s3_key, max_index_faces)
        face_records = resp['FaceRecords']
        logger.info("Found %s faces in %s" % (len(face_records), photo_id))
        if photo_id:
            search_by_photo(db_conn, photo_id, collection_id, max_search_faces, face_records)
        elif user_id:
            search_by_profile(db_conn, user_id, s3_key, collection_id, max_search_faces, face_records)
        else:
            logger.error("Requires either photo_id or face_id")
    except Exception as e:
        logger.error("Unable to add photo %s to collection %s. %s" % (s3_key, collection_id, e))
