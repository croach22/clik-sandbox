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

    # Insert if unique, returns event_registration id
    def to_insert_string(self):
        fields = []
        values = []
        for key, val in vars(self).items():
            if val is not None:
                fields.append(key)
                values.append(str(val))
        fields_str = ', '.join(fields)
        values_str = ', '.join(values)
        sql = f"""WITH e AS(
                        INSERT INTO event_registrations (${fields_str})
                               VALUES (${values_str})
                        ON CONFLICT DO NOTHING
                        RETURNING id
                    )
                    SELECT * FROM e
                    UNION
                        SELECT id FROM event_registrations WHERE event_id=${self.event_id} AND user_id=${self.user_id};
                """

        return sql
