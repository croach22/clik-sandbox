import datetime

from common.database_model import DatabaseModel


def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val


def select_by_face_id(face_id):
    sql = """SELECT id FROM users WHERE profile_face_id = '%s'""" % face_id

    return sql


def select_by_email(email: str):
    sql = """SELECT id FROM users WHERE email = '%s'""" % email

    return sql


def select_by_sub(sub: str):
    sql = """SELECT id FROM users WHERE sub = '%s'""" % sub

    return sql


def select_by_phone_number(phone_number: str):
    sql = """SELECT id, user_pool  FROM users 
                WHERE phone_number = '%s'
                ORDER BY id DESC""" % phone_number

    return sql


def select_profile_by_id(user_id: int):
    sql = """SELECT email, profile_photo_key FROM users WHERE id = %s""" % user_id

    return sql


class User(DatabaseModel):

    table_name = 'users'

    def __init__(self, dict_in):
        self.id = dict_in.get('user_id')
        self.first_name = quoted(dict_in.get('first_name'))
        self.last_name = quoted(dict_in.get('last_name'))
        self.email = quoted(dict_in.get('email'))
        self.phone_number = quoted(dict_in.get('phone_number'))
        self.profile_photo_key = quoted(dict_in.get('profile_photo_key'))
        self.profile_face_id = quoted(dict_in.get('profile_face_id'))
        self.sub = quoted(dict_in.get('sub'))
        self.user_pool = quoted(dict_in.get('user_pool'))
        self.user_type_id = dict_in.get('user_type_id') or 1
        self.created_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()
        self.modified_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()

    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ', '.join(fields)
        values_str = ', '.join(values)
        sql = """INSERT INTO users (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)

        return sql

    def to_update_profile_photo_string(self):
        sql = """UPDATE users SET \
            profile_photo_key=%s, \
            profile_face_id=%s, 
            modified_time=%s \
            WHERE id=%s RETURNING id;""" % (self.profile_photo_key,
                                            self.profile_face_id,
                                            self.modified_time,
                                            self.id)

        return sql

    def to_update_sub_string(self):
        sql = """UPDATE users SET \
            sub=%s, 
            user_pool=%s,
            modified_time=%s \
            WHERE id=%s RETURNING id;""" % (self.sub,
                                            self.user_pool,
                                            self.modified_time,
                                            self.id)

        return sql

    def to_update_phone_by_sub(self):
        sql = """UPDATE users SET phone_number=%s WHERE sub=%s RETURNING id;""" % (self.phone_number, self.sub)

        return sql
