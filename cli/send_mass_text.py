import json
from twilio.rest import Client


def send_mass_text(numbers_file: str, text_file: str, account_sid: str, auth_token: str):
    client = Client(account_sid, auth_token)

    text_f = open(text_file, 'r')
    text_body = text_f.read()

    numbers_f = open(numbers_file, 'r')
    j = json.load(numbers_f)
    numbers = j['numbers']

    success_sends = []
    fail_sends = []
    for number in numbers:
        try:
            message = client.messages \
                .create(
                body=text_body,
                from_='+15617654556',
                to=number
            )
            if not message.error_code:
                success_sends.append(number)
                if len(success_sends) % 20:
                    print("Successfully sent %s messages" % (len(success_sends)))
            else:
                fail_sends.append(number)
                print("%s Error while sending message. %s" % (message.error_code, message.error_message))
        except Exception as e:
            print("Error while sending message to %s. %s" % (number, e))

    print("DONE. success_n=%s, fail_n=%s, failed=%s" % (len(success_sends), len(fail_sends), fail_sends))

    text_f.close()
