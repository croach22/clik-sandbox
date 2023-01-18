import json
import db
import db_secret_manager
import logging
import os
from twilio.rest import Client

logger = logging.getLogger()
logger.setLevel(logging.INFO)

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

account_sid = os.environ['TWILIO_ACCOUNT_SID']
auth_token = os.environ['TWILIO_AUTH_TOKEN']
client = Client(account_sid, auth_token)

def lambda_handler(event, context):
    message = client.messages \
        .create(
        body="What's up beast",
        from_='+15617654556',
        to='+17817898144'
    )

    print(message.sid)

    return {
        'statusCode': 200,
        'body': json.dumps('Hello from Lambda!')
    }
