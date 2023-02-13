import logging
from common import db, db_secret_manager
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

def lambda_handler(event, context):
    logger.info("Post signup confirmation")
    attrs = event.get("request").get("userAttributes")
    email = attrs.get("email")
    sub = attrs.get("sub")

    handle(db_conn, email, sub)

    return event
