import json
import logging
from common.face_match import (
    get_phone_number,
    get_user_to_unsent_matches,
    has_sent_match,
    update_delivery_status,
)

from common.face_match import FaceMatchOutput
from typing import List

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def get_url(event_id: int):
    return "https://clikphotos.app/login?eventid={}".format(event_id)


def get_body(is_first_send: bool, event_name: str, event_id: int):
    if is_first_send:
        return "Clik found photos of you at {}! " "View your photos here: {}".format(
            event_name, get_url(event_id)
        )
    else:
        return (
            "We found some more photos of you at {}! View new photos here: {}".format(
                event_name, get_url(event_id)
            )
        )


def handle(db_conn, twilio_client):
    user_to_matches = get_user_to_unsent_matches(db_conn)

    success_matches = []
    fail_matches = []
    for user_id in user_to_matches.keys():
        matches: List[FaceMatchOutput] = user_to_matches[user_id]
        try:
            phone_number = get_phone_number(user_id, db_conn)
            is_first_send = not has_sent_match(user_id, db_conn)
            event_name = matches[-1].event_name
            event_id = matches[-1].event_id
            body = get_body(is_first_send, event_name, event_id)
            message = None
            if phone_number:
                message = twilio_client.messages.create(
                    body=body, from_="+15513023582", to=phone_number
                )
            if message and not message.error_code:
                success_matches.extend(map(lambda m: m.id, matches))
            else:
                fail_matches.extend(map(lambda m: m.id, matches))
                logger.warning(
                    "%s Error while sending message. %s"
                    % (message.error_code, message.error_message)
                )
        except Exception as e:
            fail_matches.extend(map(lambda m: m.id, matches))
            logger.error("Unable to send message for %s %s" % (user_id, e))

    update_delivery_status(success_matches, fail_matches, db_conn)

    exit_message = "Done sending matches. %s successful, %s failed" % (
        len(success_matches),
        len(fail_matches),
    )
    logger.info(exit_message)

    return {"statusCode": 200, "body": json.dumps(exit_message)}
