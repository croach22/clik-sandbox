from random import randint


def get_body(secret_login_code):
    return "Your Clik authentication code is: %s" % secret_login_code


def handle(event, twilio_client):
    response = event.get('response')
    request = event.get('request')
    session = request.get('session')
    if (not session) or len(session) == 0:
        secret_login_code = randint(100000, 999999)

        # send Notification
        phone_number = request.get('userAttributes').get('phone_number')
        message = twilio_client.messages \
            .create(
                body=get_body(secret_login_code),
                from_='+15617654556',
                to=phone_number
            )
    else:
        previous_challenge = session[0]
        secret_login_code = previous_challenge.get('challengeMetadata')
    response.update({
        'privateChallengeParameters': {'answer': secret_login_code},
        'challengeMetadata': secret_login_code,
        'publicChallengeParameters': {
            'answer': secret_login_code
        }
    })

    return event
