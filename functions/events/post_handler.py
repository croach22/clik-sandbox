import base64
import io
import json
import logging
import random
import string

from common.access_level import AccessLevel
from common.event import Event
import common.db as db

logger = logging.getLogger()
logger.setLevel(logging.INFO)

bucket = "albumcoverphotos"
key_len = 12

create_album_arn = "arn:aws:lambda:us-east-1:193679380071:function:createAlbum"
create_event_registration_arn = "arn:aws:lambda:us-east-1:193679380071:function:createEventRegistration"


def handle(db_conn,
           s3_client,
           lambda_client,
           sub: str,
           event_payload: dict):
    # TODO::
    # 1) Handle image properly --> DONE
    # 2) Write test for create
    # 3) Make sure we are handling timestamps correctly
    # 4) Create album for event, call lambda client probably - Lambda call
    # 5) Add event registration for user with access permission - Lambda call

    # Extras I would love to do
    # - Validate payload
    # - Refactor s3 composition, would probably need some scoping
    cover_photo = event_payload.get("cover_photo")
    cover_photo_f = io.BytesIO(base64.b64decode(cover_photo))

    try:
        logger.info("Uploading cover photo for %s" % sub)
        s3_key = ''.join(random.choices(string.ascii_uppercase +
                                        string.digits, k=key_len)) + '.png'
        s3_client.upload_fileobj(Fileobj=cover_photo_f,
                                 Bucket=bucket,
                                 Key=s3_key)
        cover_photo_url = "https://%s.s3.amazonaws.com/%s" % (bucket, s3_key)
        event_payload["cover_photo_url"] = cover_photo_url
    except Exception as e:
        logger.error("Unable to update cover photo, e=%s" % e)

    event = Event(event_payload)

    try:
        event_id = db.execute_query(db_conn, event.to_insert_string())
    except Exception as error:
        logger.info("Unable to create album, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    # Add event registration and an album for the event asynchronously
    create_album_payload = {'name': event.name or 'event_%s' % event_id, 'event_id': event_id}
    try:
        lambda_client.invoke(
            FunctionName=create_album_arn,
            InvocationType='Event',
            Payload=json.dumps(create_album_payload)
        )
    except Exception as e:
        logger.error("Unable to create album for event %s" % event_id)
        return {
            'statusCode': 500,
            'body': json.dumps("Album creation failure")
        }

    event_registration_payload = {"event_id": event_id, "access_level": AccessLevel.EDIT.value}
    try:
        lambda_client.invoke(
            FunctionName=create_event_registration_arn,
            InvocationType='Event',
            Payload=json.dumps(event_registration_payload)
        )
    except Exception as e:
        logger.warning("Unable to create event registration for event=%s, sub=%s" % (event_id, sub))

    response = {'event_id': event_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
