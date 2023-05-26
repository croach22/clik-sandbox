import json
import logging
from common.album import Album
import common.db as db

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(conn, name: str, event_id: int):
    album = Album(name, event_id)

    sql = album.to_insert_string()
    try:
        album_id = db.execute_query(conn, sql)
    except Exception as error:
        logger.info("Unable to create album, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    response = {'album_id': album_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
