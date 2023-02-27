from common import db_secret_manager
from common import db

import logging

from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    photo_id = event.get("photo_id")
    user_id = event.get("user_id")
    collection_id = event.get("collection_id")
    bucket = event.get("bucket")
    s3_key = event.get("s3_key")
    max_index_faces = event.get("max_index_faces")
    max_search_faces = event.get("max_search_faces")

    return handle(db_conn,
                  photo_id,
                  user_id,
                  collection_id,
                  bucket,
                  s3_key,
                  max_index_faces,
                  max_search_faces)
