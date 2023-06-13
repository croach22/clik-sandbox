import logging
from typing import Optional, List

from common import db, rekognition
from common.event_registration import EventRegistration
from common.face_match import FaceMatch
from common.photo import get_denormed_photo
from common.database_models.user import User

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def search_by_photo(
    db_conn,
    photo_id: int,
    collection_id: str,
    max_search_faces: int,
    face_records: dict,
):
    face_matches_to_register = []
    for face_record in face_records:
        try:
            face_id = face_record["Face"]["FaceId"]
            face_matches = rekognition.search_faces_by_album_face(
                collection_id, face_id, max_search_faces, db_conn, photo_id
            )
            face_matches_to_register.extend(face_matches)
        except Exception as e:
            logger.error("Unable to search by album face for %s, %s" % (photo_id, e))

    return face_matches_to_register


def search_by_profile(
    db_conn,
    user_id: int,
    s3_key: str,
    collection_id: str,
    max_search_faces: int,
    face_records: dict,
):
    if len(face_records) > 1:
        # Unexpected behavior at this time
        logger.warning("Searching multiple profiles for %s" % user_id)

    face_matches_to_register = []
    for face_record in face_records:
        try:
            face_id = face_record["Face"]["FaceId"]
            face_matches = rekognition.search_faces_by_profile(
                collection_id, face_id, max_search_faces, db_conn, user_id
            )
            face_matches_to_register.extend(face_matches)

            user = User(
                {
                    "user_id": user_id,
                    "profile_photo_key": s3_key,
                    "profile_face_id": face_id,
                }
            )
            query = user.to_update_query(user_id)

            _ = db.execute_sanitized_query(db_conn, query)
        except Exception as e:
            logger.error(
                "Unable to search album collection for user. %s, %s" % (user_id, e)
            )

    return face_matches_to_register


def handle(
    db_conn,
    photo_id: Optional[int],
    user_id: Optional[int],
    collection_id: str,
    bucket: str,
    s3_key: str,
    max_index_faces: int,
    max_search_faces: int,
    external_image_id: Optional[str],
):
    face_matches_to_register: List[FaceMatch] = []
    try:
        resp = rekognition.index_faces(
            collection_id, bucket, s3_key, max_index_faces, external_image_id
        )
        face_records = resp["FaceRecords"]
        logger.info("Found %s faces in %s" % (len(face_records), photo_id))
        if photo_id:
            face_matches_to_register = search_by_photo(
                db_conn, photo_id, collection_id, max_search_faces, face_records
            )
        elif user_id:
            face_matches_to_register = search_by_profile(
                db_conn, user_id, s3_key, collection_id, max_search_faces, face_records
            )
        else:
            logger.error("Requires either photo_id or face_id")
    except Exception as e:
        logger.error(
            "Unable to add photo %s to collection %s. %s" % (s3_key, collection_id, e)
        )

    for fm in face_matches_to_register:
        try:
            photo = get_denormed_photo(fm.photo_id, db_conn)
            if photo:
                er = EventRegistration(photo.event_id, fm.user_id)
                sql = er.to_insert_string()
                db.execute_query(db_conn, sql)
                logger.info(
                    "Registered user %s for event %s" % (er.user_id, er.event_id)
                )
        except Exception as e:
            logger.warning(
                "Unable to attempt registration for user=%s, photo=%s: %s"
                % (fm.user_id, fm.photo_id, e)
            )
