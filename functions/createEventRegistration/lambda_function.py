import json
from common import db, db_secret_manager
import logging

from common.access_level import AccessLevel
from handler import handle

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)


'''
TODO:
1) Add access-level column to EventRegistration table defaulting to "Read"
2) Modify EventRegistration DTO to handle new field
3) Add Access Level enum to commons
4) Modify create album to take owner IDs that register events accordingly
5) Update create album CLI to also handle this argument
6) Look into building an authorizer
  a) Can be used in multiple functions
  b) Checks that a user has edit access before they call the function
'''


def lambda_handler(event, context):
    logger.info("Creating event registration...")
    sub = None
    try:
        sub = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    except:
        logger.warning("Missing sub or JWT")

    if not sub:
        return {
            'statusCode': 401,
            'body': json.dumps({'message': 'Unauthorized'})
        }

    payload = json.loads(event.get("body"))
    event_id = payload.get("event_id")
    access_level = AccessLevel(payload.get("access_level") or "read")

    return handle(db_conn, sub, event_id, access_level)
