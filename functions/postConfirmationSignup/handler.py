from common import db
from common.user import User, select_by_email

def handle(db_conn, email, sub):
    res = db.execute_query_all(db_conn, select_by_email(email))
    exists = len(res) > 0
    if exists:
        data = {
            "user_id": res[0],
            "email": email,
            "sub": sub,
        }
    else:
        data = {
            "email": email,
            "sub": sub,
        }

    user = User(data)

    sql = user.to_update_sub_string() if exists else user.to_insert_string()
    db.execute_query(sql)

