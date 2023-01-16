import datetime


def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val


class FaceMatch:

    def __init__(self, user_id, face_id, photo_id, match_confidence, delivery_status = 1):
        self.user_id = user_id
        self.face_id = quoted(face_id)
        self.photo_id = photo_id
        self.match_confidence = match_confidence
        self.delivery_status = delivery_status
        self.created_time = 'TIMESTAMP \'%s\'' % datetime.datetime.now()

    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ', '.join(fields)
        values_str = ', '.join(values)
        sql = """INSERT INTO face_matches (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)

        return sql
