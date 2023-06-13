from common import db
from common import db_secret_manager
import os
from twilio.rest import Client
from handler import handle

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

account_sid = os.environ["TWILIO_ACCOUNT_SID"]
auth_token = os.environ["TWILIO_AUTH_TOKEN"]
client = Client(account_sid, auth_token)


def lambda_handler(event, context):
    return handle(db_conn, client)
