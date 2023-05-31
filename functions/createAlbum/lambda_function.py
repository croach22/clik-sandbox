import common.db_secret_manager as db_secret_manager
import common.db as db
import json
import logging
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Creating album...")
    payload = json.loads(event.get("body"))

    return handle(db_conn, payload.get("name"), payload.get("event_id"))
