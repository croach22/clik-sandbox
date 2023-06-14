import os
from twilio.rest import Client
from handler import handle

account_sid = os.environ["TWILIO_ACCOUNT_SID"]
auth_token = os.environ["TWILIO_AUTH_TOKEN"]
client = Client(account_sid, auth_token)


def lambda_handler(event, context):
    return handle(event, client)
