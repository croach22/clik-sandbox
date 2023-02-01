import os
from twilio.rest import Client
def send_message():
    account_sid = os.environ['TWILIO_ACCOUNT_SID']
    auth_token = os.environ['TWILIO_AUTH_TOKEN']
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        body="What up little boi",
        from_='+15617654556',
        to='+15864899793'
    )

    print(message.sid)


def main():
    send_message()


if __name__ == "__main__":
    main()
