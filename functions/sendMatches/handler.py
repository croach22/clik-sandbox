import json
import logging
from common.face_match import get_phone_number, get_user_to_unsent_matches, has_sent_match, update_delivery_status

logger = logging.getLogger()
logger.setLevel(logging.INFO)

from_email = 'info@clik.photos'
from_number = '+15617654556'


def get_url(user_id):
    return "https://clikphotos.app/gallery?user_id=%s" % user_id


def get_body(is_first_send, user_id):
    if is_first_send:
        return "Clik found photos of you at your event! " \
               "View your photos here: %s" % get_url(user_id)
    else:
        return "We found some more photos of you! View new photos here: %s" % get_url(user_id)


def handle(db_conn, twilio_client):
    user_id_to_user = get_user_to_unsent_matches(db_conn)

    success_matches = []
    fail_matches = []
    for user_id in user_id_to_user.keys():
        user = user_id_to_user[user_id]
        try:
            phone_number, email = user.phone_number, user.email
            is_first_send = not has_sent_match(user_id, db_conn)
            body = get_body(is_first_send, user_id)
            message = twilio_client.messages \
                .create(
                body=body,
                from_=from_number,
                to=phone_number
            )
            if not message.error_code:
                success_matches.extend(user)
            else:
                fail_matches.extend(user)
                logger.warning("%s Error while sending message. %s" % (message.error_code, message.error_message))
        except Exception as e:
            fail_matches.extend(user)
            logger.error("Unable to send message for %s %s" % (user_id, e))

    update_delivery_status(success_matches, fail_matches, db_conn)

    exit_message = "Done sending matches. %s successful, %s failed" % (len(success_matches), len(fail_matches))
    logger.info(exit_message)

    return {
        'statusCode': 200,
        'body': json.dumps(exit_message)
    }


class MessageSender:

    def __init__(self, email_client, twilio_client):
        self.email_client = email_client
        self.twilio_client = twilio_client
    def send_email(self):
        body_html = f"""<html>
                <head></head>
                <body>
                  <h2>Email from AWS SES!</h2>
                  <br/>
                  <p>This was sent from a Python Lambda using boto3</p> 
                </body>
                </html>
                            """

        email_message = {
            'Body': {
                'Html': {
                    'Charset': 'utf-8',
                    'Data': body_html,
                },
            },
            'Subject': {
                'Charset': 'utf-8',
                'Data': "Hello from AWS SES",
            },
        }

        ses_response = self.email_client.send_email(
            Destination={
                'ToAddresses': ['to@some_email.com'],
            },
            Message=email_message,
            Source=from_email,
            ConfigurationSetName=config_set_name,
        )

        print(f"ses response id received: {ses_response['MessageId']}.")

    def send_sms_message(self, message: str, to_number: str):
        message = self.twilio_client.messages \
            .create(
            body=message,
            from_=from_number,
            to=to_number
        )
        if message.error_code:
            logger.warning("%s Error while sending message. %s" % (message.error_code, message.error_message))
            raise Exception("Failed to send message")
