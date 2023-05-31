from common import db_secret_manager
from common import db

import logging

from match_faces_model import MatchFacesModel
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating photo for album...")
    mfm = MatchFacesModel(**event)

    return handle(db_conn,
                  mfm.photo_id,
                  mfm.user_id,
                  mfm.collection_id,
                  mfm.bucket,
                  mfm.s3_key,
                  mfm.max_index_faces,
                  mfm.max_search_faces,
                  mfm.external_image_id)
