import json
import db
import db_secret_manager
import logging
import os
from face_match import get_phone_number, get_user_to_unsent_matches, update_delivery_status
from twilio.rest import Client

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

account_sid = os.environ['TWILIO_ACCOUNT_SID']
auth_token = os.environ['TWILIO_AUTH_TOKEN']
client = Client(account_sid, auth_token)


def lambda_handler(event, context):
    user_to_matches = get_user_to_unsent_matches(db_conn)

    success_matches = []
    fail_matches = []
    for user_id in user_to_matches.keys():
        matches = user_to_matches[user_id]
        try:
            phone_number = get_phone_number(user_id, db_conn)
            body = "Come check out Clik! The photographer " \
                   "from tonight wants to share %s photos with you" % len(matches)
            message = client.messages \
                .create(
                    body=body,
                    from_='+15617654556',
                    to=phone_number
                )
            if not message.error_code:
                success_matches.extend(matches)
            else:
                fail_matches.extend(matches)
                logger.warning("%s Error while sending message. %s" % (message.error_code, message.error_message))
        except Exception as e:
            fail_matches.extend(matches)
            logger.error("Unable to send message for %s %s" % (user_id, e))

    update_delivery_status(success_matches, fail_matches, db_conn)

    exit_message = "Done sending matches. %s successful, %s failed" % (len(success_matches), len(fail_matches))
    logger.info(exit_message)

    return {
        'statusCode': 200,
        'body': json.dumps(exit_message)
    }
