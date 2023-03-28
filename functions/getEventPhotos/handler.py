import json
from common import db
from common.user_match_links import format_link


def get_sql(event_id):
    return """
    SELECT a.id, p.id FROM photos p
    INNER JOIN albums a ON p.album_id = a.id
    WHERE a.event_id = %s;
    """ % event_id


def handle(db_conn, event_id):
    sql = get_sql(event_id)

    res = db.execute_query_all(db_conn, sql)
    links = []
    for album_id, photo_id in res:
        links.append(format_link(album_id, photo_id))

    return {
        'statusCode': 200,
        'body': json.dumps({'match_links': links})
    }
