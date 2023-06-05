from datetime import datetime
import json
import logging

from common.database_models.event import Event

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(db_conn, event_id: int):
    event = Event()
    found = event.select_from_id(db_conn, event_id)

    if not found:
        return {
            'statusCode': 404,
            'body': "Unable to find event"
        }

    response = {'event': event.to_dict()}

    def datetime_serializer(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()

    return {
        'statusCode': 200,
        'body': json.dumps(response, default=datetime_serializer)
    }
