import json
import logging
from common.face_match import get_phone_number, get_user_to_unsent_matches, has_sent_match, update_delivery_status

logger = logging.getLogger()
logger.setLevel(logging.INFO)

config_set_name = 'clik-config-set-1'
from_email = 'info@clik.photos'
from_number = '+15617654556'


def get_url():
    return "https://clikphotos.app/login"


def get_body(is_first_send):
    if is_first_send:
        return "Clik found photos of you at your event! " \
               "View your photos here: %s" % get_url()
    else:
        return "We found some more photos of you! View new photos here: %s" % get_url()


def handle(db_conn, ses_client, twilio_client):
    message_sender = MessageSender(ses_client, twilio_client)

    user_id_to_user = get_user_to_unsent_matches(db_conn)

    success_matches = []
    fail_matches = []
    for user_id in user_id_to_user.keys():
        user = user_id_to_user[user_id]
        try:
            is_first_send = not has_sent_match(user_id, db_conn)
            body = get_body(is_first_send)
            if user.phone_number:
                message_sender.send_sms_message(body, user.phone_number)
                success_matches.append(user_id)
            elif user.email:
                message_sender.send_email(body, user.email)
                success_matches.append(user_id)
            else:
                logger.error("Missing email and phone number and user %s" % user_id)
        except Exception as e:
            fail_matches.extend(user_id)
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

    def send_email(self, message, to_email):
        body_html = f"""<html>
                <head></head>
                <body>
                  <h2>Clik Photos</h2>
                  <br/>
                  <p>%s</p> 
                </body>
                </html>
                            """ % message

        email_message = {
            'Body': {
                'Html': {
                    'Charset': 'utf-8',
                    'Data': body_html,
                },
            },
            'Subject': {
                'Charset': 'utf-8',
                'Data': 'Clik found photos of you!',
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
