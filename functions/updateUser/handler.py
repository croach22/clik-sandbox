import logging
import json
from common import db
from common.database_models.user import User, select_by_sub
from common.db import FetchMethod

from user_model import UserModel

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, user_model: UserModel):
    user = User(user_model.dict())

    sql = select_by_sub(user_model.sub)
    user_id = db.execute_query(db_conn, sql)
    query = user.to_update_query(user_id)
    try:
        user_id = db.execute_sanitized_query(db_conn, query, fetch=FetchMethod.ONE)
    except Exception as error:
        logger.info("Unable to update user with new phone_number, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to update user')
        }

    response = {'user_id': user_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
