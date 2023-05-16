import base64
import io
import json
import logging
import random
import string

from common.event import Event
import common.db as db
import event_input_model

logger = logging.getLogger()
logger.setLevel(logging.INFO)

bucket = "albumcoverphotos"
key_len = 12

create_album_arn = "arn:aws:lambda:us-east-1:193679380071:function:createAlbum"
create_event_registration_arn = "arn:aws:lambda:us-east-1:193679380071:function:createEventRegistration"


def handle(db_conn,
           s3_client,
           sub: str,
           event_payload: dict):
    # TODO::
    # 1) Modify create album to not have to worry about acls, might be a significant refactor
    # 2) Add appropriate authorizers, ABAC and RBAC, I think I could just add it in the top of the lambda_function, maybe something to verify the jwt
    # 4) Delete endpoints, event + photos
    event_model = event_input_model.EventModel(**event_payload)

    if event_model.cover_photo:
        cover_photo_f = io.BytesIO(base64.b64decode(event_model.cover_photo))

        try:
            logger.info("Uploading cover photo for %s" % sub)
            s3_key = ''.join(random.choices(string.ascii_uppercase +
                                            string.digits, k=key_len)) + '.png'
            s3_client.upload_fileobj(Fileobj=cover_photo_f,
                                     Bucket=bucket,
                                     Key=s3_key)
            cover_photo_url = "https://%s.s3.amazonaws.com/%s" % (bucket, s3_key)
            event_model.cover_photo_url = cover_photo_url
        except Exception as e:
            logger.error("Unable to update cover photo, e=%s" % e)

    event = Event(event_model.dict())

    try:
        event_id = db.execute_sanitized_query(db_conn, event.to_update_query(), fetch=db.FetchMethod.ONE)
    except Exception as error:
        logger.info("Unable to update event, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create album')
        }

    # Not found
    if not event_id:
        return {
            'statusCode': 404,
            'body': json.dumps('Event not found')
        }

    response = {'event_id': event_id}

    return {
        'statusCode': 200,
        'body': json.dumps(response)
    }
