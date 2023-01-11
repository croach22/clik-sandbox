import datetime


def quoted(val):
    if val is None:
        return val
    else:
        return '\'%s\'' % val


class Album:

    def __init__(self, dict_in):
        self.name = quoted(dict_in.get('name'))
        self.event_id = dict_in.get('event_id')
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
        sql = """INSERT INTO albums (%s) VALUES(%s) RETURNING id;""" % (fields_str, values_str)

        return sql
