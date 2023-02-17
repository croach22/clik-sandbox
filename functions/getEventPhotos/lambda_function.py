import json
from common import db, db_secret_manager
import logging
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


def lambda_handler(event, context):
    logger.info("Retreiving event photos...")
    payload = json.loads(event.get("body"))
    event_id = payload.get('event_id')

    return handle(db_conn, event_id)
