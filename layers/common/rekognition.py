from typing import Optional

import boto3
import logging
from common import db
from common.database_models import user
from common.face_match import FaceMatch

logger = logging.getLogger()
logger.setLevel(logging.INFO)

profile_bucket = "clikprofileimages"
threshold = 85


# If there isn't a photo_id passed in, parse it from the externalImageId
def search_faces_by_album_photo(
        collection_id, bucket, s3_key, max_faces, db_conn, photo_id
):
    rekognition = boto3.client("rekognition")

    response = rekognition.search_faces_by_image(
        CollectionId=collection_id,
        Image={"S3Object": {"Bucket": bucket, "Name": s3_key}},
        FaceMatchThreshold=threshold,
        MaxFaces=max_faces,
    )

    face_matches = response["FaceMatches"]
    logger.info("Found %s face matches" % len(face_matches))
    for match in face_matches:
        try:
            face_id = match["Face"]["FaceId"]
            match_confidence = match["Similarity"]

            logger.info(
                "Got match for %s with score of %s" % (face_id, match_confidence)
            )

            user_id = db.execute_query(db_conn, user.select_by_face_id(face_id))

            face_match = FaceMatch(user_id, face_id, photo_id, match_confidence)
            sql = face_match.to_insert_string()
            _ = db.execute_query(db_conn, sql)
        except Exception as e:
            logger.error(
                "Trouble parsing face matches, photo_id=%s, %s" % (photo_id, e)
            )

    return response


def search_faces_by_album_face(collection_id, face_id, max_faces, db_conn, photo_id):
    rekognition = boto3.client("rekognition")

    response = rekognition.search_faces(
        CollectionId=collection_id,
        FaceId=face_id,
        FaceMatchThreshold=threshold,
        MaxFaces=max_faces,
    )

    face_matches = response["FaceMatches"]
    logger.info("Found %s face matches for %s" % (len(face_matches), face_id))
    face_matches_persisted = []
    for match in face_matches:
        try:
            face_id = match["Face"]["FaceId"]
            external_image_id = match["Face"]["ExternalImageId"]
            match_confidence = match["Similarity"]
            bucket, s3_key = parse_external_image_id(external_image_id)

            if bucket == profile_bucket:
                logger.info(
                    "Got match for %s with score of %s" % (face_id, match_confidence)
                )

                user_id = int(s3_key[:-4])  # remove extension
                face_match = FaceMatch(user_id, face_id, photo_id, match_confidence)
                sql = face_match.to_insert_string()
                _ = db.execute_query(db_conn, sql)
                face_matches_persisted.append(face_match)
        except Exception as e:
            logger.error("Trouble parsing face matches, face_id=%s, %s" % (face_id, e))

    return face_matches_persisted


def search_faces_by_profile(collection_id, face_id, max_faces, db_conn, user_id):
    rekognition = boto3.client("rekognition")

    response = rekognition.search_faces(
        CollectionId=collection_id,
        FaceId=face_id,
        FaceMatchThreshold=threshold,
        MaxFaces=max_faces,
    )

    face_matches = response["FaceMatches"]
    logger.info("Found %s face matches" % len(face_matches))
    face_matches_persisted = []
    for match in face_matches:
        try:
            face_id = match["Face"]["FaceId"]
            external_image_id = match["Face"]["ExternalImageId"]
            match_confidence = match["Similarity"]
            bucket, s3_key = parse_external_image_id(external_image_id)

            if bucket != profile_bucket:
                logger.info(
                    "Got match for %s with score of %s" % (face_id, match_confidence)
                )

                matched_photo_id = int(s3_key[:-4])  # remove extension
                face_match = FaceMatch(
                    user_id, face_id, matched_photo_id, match_confidence
                )
                sql = face_match.to_insert_string()
                _ = db.execute_query(db_conn, sql)
                face_matches_persisted.append(face_match)
        except Exception as e:
            logger.error("Trouble parsing face matches, %s" % e)

    return face_matches_persisted


def index_faces(
        collection_id: str,
        bucket: str,
        s3_key: str,
        max_faces: int,
        external_image_id: Optional[str],
):
    rekognition = boto3.client("rekognition")
    if not external_image_id:
        external_image_id = "%s:%s" % (bucket, s3_key)

    response = rekognition.index_faces(
        CollectionId=collection_id,
        Image={"S3Object": {"Bucket": bucket, "Name": s3_key}},
        ExternalImageId=external_image_id,
        MaxFaces=max_faces,
        QualityFilter="AUTO",
        DetectionAttributes=["ALL"],
    )

    return response


def parse_external_image_id(external_image_id: str):
    bucket, s3_key = None, None
    parts = external_image_id.split(":")
    if len(parts) == 1:
        s3_key = parts[0]
    elif len(parts) == 2:
        bucket, s3_key = parts[0], parts[1]
    else:
        logger.error("Too many parts in externalImageId %s" % external_image_id)

    return bucket, s3_key
