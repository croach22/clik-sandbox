import boto3
import os
from twilio.rest import Client
from common import db
from common import db_secret_manager
from handler import handle

db_config = db_secret_manager.get_secrets()
db_conn = db.get_conn(db_config)

account_sid = os.environ['TWILIO_ACCOUNT_SID']
auth_token = os.environ['TWILIO_AUTH_TOKEN']

twilio_client = Client(account_sid, auth_token)
ses_client = boto3.client('ses')

def lambda_handler(event, context):
    return handle(db_conn, ses_client, twilio_client)
