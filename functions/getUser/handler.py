import json
from common import db
from common.user import select_profile_by_id

def format_link(s3_key):
    return "https://clikprofileimages.s3.amazonaws.com/%s" % s3_key

def handle(db_conn, user_id: int):
    sql = select_profile_by_id(user_id)
    email, profile_photo_key = db.execute_query(db_conn, sql)

    profile_photo_link = format_link(profile_photo_key) if profile_photo_key else None

    response = {'email': email, 'profile_photo_link': profile_photo_link}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
