import datetime

def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val

class User:

    def __init__(self, dict_in):
        self.first_name = quoted(dict_in.get('first_name'))
        self.last_name = quoted(dict_in.get('last_name'))
        self.email = quoted(dict_in.get('email'))
        self.phone_number = quoted(dict_in.get('phone_number'))
        self.profile_photo_url = quoted(dict_in.get('profile_photo_url'))
        self.user_type_id = dict_in.get('user_type_id') or 1
        self.created_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()

    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                print(key, val)
                fields.append(key)
                values.append(str(val))
        fields_str = ', '.join(fields)
        values_str = ', '.join(values)
        sql = """INSERT INTO users (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)
        print(sql)

        return sql

