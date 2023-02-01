import json
from common.user_match_links import get_user_match_links, get_user_metadata, update_delivery_status


def handle(db_conn, user_id: int):
    matches = get_user_match_links(user_id, db_conn)
    first_name, last_name = get_user_metadata(user_id, db_conn)

    payload = {'match_links': [*set(matches)],
               'user_metadata': {
                   'first_name': first_name,
                   'last_name': last_name
               }
               }

    update_delivery_status(user_id, db_conn)

    return {
        'statusCode': 200,
        'body': json.dumps(payload)
    }
