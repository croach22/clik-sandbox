import json
import cognitojwt
import logging
import phonenumbers
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def handle(cognito_client,
           user_pool_id: str,
           client_id: str,
           session: str,
           phone_number_str: str,
           auth_code: str):
    phone_number = phonenumbers.parse(phone_number_str, 'US')
    if not is_valid_phone_number(phone_number):
        logger.warning("%s is not a valid phone number" % phone_number_str)
        return {
            'statusCode': 400,
            'body': "Invalid phone number"
        }

    normalized_phone_number = normalize_phone_number(phone_number)

    access_token, cognito_groups, next_session, error_msg = None, [], None, None
    try:
        response = cognito_client.respond_to_auth_challenge(ChallengeName="CUSTOM_CHALLENGE",
                                                            ClientId=client_id,
                                                            Session=session,
                                                            ChallengeResponses={
                                                                "USERNAME": normalized_phone_number,
                                                                "ANSWER": auth_code
                                                            })

        auth_result = response.get("AuthenticationResult")
        if auth_result:
            access_token = auth_result.get("AccessToken")
            if access_token:
                cognito_groups = get_cognito_groups(user_pool_id, access_token)
        next_session = response.get("Session")
    except ClientError as e:
        error_code = e.response.get('Error').get('Code')
        error_msg = e.response.get('Error').get('Message')
        logger.warning("Error when responding to auth challenge, code=%s, message=%s" % (error_code, error_msg))

    # return session
    return {
        'statusCode': 400 if error_msg else 200,
        'body': json.dumps({"session": next_session,
                            "access_token": access_token,
                            "cognito_groups": cognito_groups,
                            "error_msg": error_msg})
    }


def is_valid_phone_number(phone_number: phonenumbers.PhoneNumber) -> bool:
    return phonenumbers.is_possible_number(phone_number) \
        and phonenumbers.is_valid_number(phone_number)


def normalize_phone_number(phone_number: phonenumbers.PhoneNumber) -> str:
    return phonenumbers.format_number(phone_number, phonenumbers.PhoneNumberFormat.E164)


def get_cognito_groups(user_pool_id: str, token: str):
    try:
        decoded_token = cognitojwt.decode(
            token,
            region='us-east-1',
            userpool_id=user_pool_id
        )
        groups = decoded_token.get('cognito:groups', [])
        return groups
    except cognitojwt.exceptions.CognitoJWTException as e:
        # Handle token decoding error
        logger.warning("Invalid token:", str(e))
        return []
