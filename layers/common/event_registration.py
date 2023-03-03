import datetime


def get_event_registrations_for_user(user_id):
    sql = """SELECT er.event_id, e.name 
                FROM event_registrations er 
                INNER JOIN events e on e.id = er.event_id 
                WHERE user_id = %s;""" % user_id

    return sql


class EventRegistration:

    def __init__(self, event_id: int, user_id: int):
        self.event_id = event_id
        self.user_id = user_id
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
        sql = """INSERT INTO event_registrations (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)

        return sql
