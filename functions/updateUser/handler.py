import logging
import json
from common import db
from common.database_models.user import User

from user_model import UserModel

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, user_model: UserModel):
    user = User(user_model.dict())

    sql = user.to_update_phone_by_sub()
    try:
        user_id = db.execute_query(db_conn, sql)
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
