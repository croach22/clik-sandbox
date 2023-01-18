import db


def gen_sql(user_id):
    return """SELECT p.album_id, p.id
    FROM face_matches m
    INNER JOIN photos p on m.photo_id = p.id
    WHERE m.user_id = %s""" % user_id


def format_link(album_id, photo_id):
    return "https://album%s.s3.amazonaws.com/%s.png" % (album_id, photo_id)


def get_user_match_links(user_id, db_conn):
    sql = gen_sql(user_id)

    res = db.execute_query_all(db_conn, sql)
    links = []
    for row in res:
        links.append(format_link(row[0], row[1]))

    return links
