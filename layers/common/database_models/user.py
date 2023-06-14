import datetime

from common.database_models.database_model import DatabaseModel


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
    sql = (
        """SELECT id, user_pool  FROM users 
                WHERE phone_number = '%s'
                ORDER BY id DESC"""
        % phone_number
    )

    return sql


def select_profile_by_id(user_id: int):
    sql = (
        """SELECT first_name, last_name, phone_number, email, profile_photo_key FROM users WHERE id = %s"""
        % user_id
    )

    return sql


class User(DatabaseModel):
    def table_name(self):
        return "users"

    def __init__(self, dict_in):
        self.id = dict_in.get("user_id")
        self.first_name = dict_in.get("first_name")
        self.last_name = dict_in.get("last_name")
        self.email = dict_in.get("email")
        self.phone_number = dict_in.get("phone_number")
        self.profile_photo_key = dict_in.get("profile_photo_key")
        self.profile_face_id = dict_in.get("profile_face_id")
        self.sub = dict_in.get("sub")
        self.user_pool = dict_in.get("user_pool")
        self.user_type_id = dict_in.get("user_type_id") or 1
        self.created_time = dict_in.get("created_time") or datetime.datetime.now()
        self.modified_time = dict_in.get("modified_time") or datetime.datetime.now()
