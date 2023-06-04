import base64
import io
import json
import logging
import random
import string

from common.access_level import AccessLevel
import common.db as db
import event_input_model
from common.database_models.event import Event
from common.utils.s3_utils import build_s3_cover_photo_link, ALBUM_COVER_PHOTO_BUCKET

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
    event_model = event_input_model.EventModel(**event_payload)

    if event_model.cover_photo:
        cover_photo_f = io.BytesIO(base64.b64decode(event_model.cover_photo))

        try:
            logger.info("Uploading cover photo for %s" % sub)
            s3_key = ''.join(random.choices(string.ascii_uppercase +
                                            string.digits, k=key_len)) + '.png'
            s3_client.upload_fileobj(Fileobj=cover_photo_f,
                                     Bucket=ALBUM_COVER_PHOTO_BUCKET,
                                     Key=s3_key)
            cover_photo_url = build_s3_cover_photo_link(s3_key)
            event_model.cover_photo_url = cover_photo_url
        except Exception as e:
            logger.error("Unable to update cover photo, e=%s" % e)

    event = Event(event_model.dict())

    try:
        event_id = db.execute_sanitized_query(db_conn, event.to_insert_query(), fetch=db.FetchMethod.ONE)
    except Exception as error:
        logger.info("Unable to create event, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    # Add event registration and an album for the event asynchronously
    create_album_payload = {'body': json.dumps({'name': event_model.name or 'event_%s' % event_id, 'event_id': event_id})}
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

    event_registration_payload = {"body": json.dumps({"event_id": event_id, "access_level": AccessLevel.EDIT.value}),
                                  "requestContext": {"authorizer": {"jwt": {"claims": {"sub": sub}}}}
                                  }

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
