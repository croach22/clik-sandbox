import datetime

def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val

class User:

    def __init__(self, dict_in):
        self.user_id = dict_in.get('user_id')
        self.profile_photo_url = quoted(dict_in.get('profile_photo_url'))
        self.modified_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()

    def to_update_string(self):
        sql = """UPDATE users SET profile_photo_url=%s, modified_time=%s \
            WHERE id=%s RETURNING id;""" % (self.profile_photo_url, self.modified_time, self.user_id)

        return sql

