from common import db


def gen_sql_matched_photos(user_id: int):
    return """SELECT p.album_id, p.id
    FROM face_matches m
    INNER JOIN photos p on m.photo_id = p.id
    WHERE m.user_id = %s""" % user_id

def gen_sql_matched_photos_by_event(user_id: int, event_id: int):
    return """SELECT p.album_id, p.id
    FROM face_matches m
    INNER JOIN photos p on m.photo_id = p.id
    INNER JOIN albums a on p.album_id = a.id
    WHERE m.user_id = %s AND a.event_id = %s""" % (user_id, event_id)


def gen_sql_user_metadata(user_id: int):
    return """SELECT first_name, last_name FROM users WHERE id = %s""" % user_id


def gen_update_delivery_status(user_id: int):
    return """UPDATE face_matches SET delivery_status = 3 WHERE user_id = %s""" % user_id


def format_link(album_id, photo_id):
    return "https://album%s.s3.amazonaws.com/%s.png" % (album_id, photo_id)


def get_user_match_links(user_id, event_id, db_conn):
    if event_id:
        sql = gen_sql_matched_photos_by_event(user_id, event_id)
    else:
        sql = gen_sql_matched_photos(user_id)

    res = db.execute_query_all(db_conn, sql)
    links = []
    for row in res:
        links.append(format_link(row[0], row[1]))

    return links


def get_user_metadata(user_id, db_conn):
    sql = gen_sql_user_metadata(user_id)

    res = db.execute_query_all(db_conn, sql)
    first_name = res[0][0]
    last_name = res[0][1]

    return first_name, last_name


def update_delivery_status(user_id, db_conn):
    sql = gen_update_delivery_status(user_id)
    db.execute_query_no_fetch(db_conn, sql)
