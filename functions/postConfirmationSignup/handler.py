import logging
from common import db
from common.user import User, select_by_email

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def handle(db_conn, email, sub):
    user_id = db.execute_query(db_conn, select_by_email(email))
    if user_id:
        data = {
            "user_id": user_id,
            "email": email,
            "sub": sub,
        }
    else:
        data = {
            "email": email,
            "sub": sub,
        }
    logger.info("Data: %s" % data)

    user = User(data)

    sql = user.to_update_sub_string() if user_id else user.to_insert_string()
    db.execute_query(db_conn, sql)

