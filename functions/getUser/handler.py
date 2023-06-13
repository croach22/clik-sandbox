import json
from common import db
from common.database_models.user import select_profile_by_id
from common.utils.s3_utils import build_s3_profile_link


def handle(db_conn, user_id: int):
    sql = select_profile_by_id(user_id)
    res = db.execute_query_all(db_conn, sql)

    first_name, last_name, phone_number, email, profile_photo_key = (
        None,
        None,
        None,
        None,
        None,
    )
    if res and len(res) > 0:
        first_name, last_name, phone_number, email, profile_photo_key = res[0]

    profile_photo_link = (
        build_s3_profile_link(profile_photo_key) if profile_photo_key else None
    )

    response = {
        "first_name": first_name,
        "last_name": last_name,
        "phone_number": phone_number,
        "email": email,
        "profile_photo_link": profile_photo_link,
    }

    return {"statusCode": 200, "body": json.dumps(response)}
