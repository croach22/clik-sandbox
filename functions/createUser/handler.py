import logging
import json
from common import db
from common.user import User

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, payload: dict):
    user = User(payload)

    sql = user.to_insert_string()
    try:
        user_id = db.execute_query(db_conn, sql)
    except Exception as error:
        logger.info("Unable to create user, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create user')
        }

    response = {'user_id': user_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
