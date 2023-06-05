import json
import logging
import phonenumbers
import random
import string
from common import db
from common.database_models.user import select_by_phone_number, User

logger = logging.getLogger()
logger.setLevel(logging.INFO)

USER_POOL = "clik-user-pool-3"


def handle(db_conn, cognito_client, client_id: str, phone_number_str: str):
    phone_number = phonenumbers.parse(phone_number_str, 'US')
    if not is_valid_phone_number(phone_number):
        logger.warning("%s is not a valid phone number" % phone_number_str)
        return {
            'statusCode': 400,
            'body': "Invalid phone number"
        }

    normalized_phone_number = normalize_phone_number(phone_number)
    # random password to ensure no one guesses, this will not actually be used anywhere else
    random_password = ''.join(random.choices(string.ascii_letters + string.digits, k=16))

    # check database for phone number
    ret = db.execute_query_all(db_conn, select_by_phone_number(normalized_phone_number))
    user_id, user_pool = None, None
    if ret:
        user_id, user_pool = ret[0]
    if user_pool != USER_POOL:
        logger.info("Signing up %s" % normalized_phone_number)
        # signup user if they don't exist
        ret = cognito_client.sign_up(Username=normalized_phone_number,
                                     Password=random_password,
                                     ClientId=client_id)
        sub = ret['UserSub']

        if user_id:
            data = {
                "user_id": user_id,
                "sub": sub,
                "user_pool": USER_POOL
            }
        else:
            data = {
                "phone_number": normalized_phone_number,
                "sub": sub,
                "user_pool": USER_POOL
            }

        user = User(data)

        query = user.to_update_query(user_id) if user_id else user.to_insert_query()
        db.execute_sanitized_query(db_conn, query)

    # initiate auth
    resp = cognito_client.initiate_auth(AuthFlow="CUSTOM_AUTH",
                                        ClientId=client_id,
                                        AuthParameters={
                                            "USERNAME": normalized_phone_number
                                        })

    # return session
    return {
        'statusCode': 200,
        'body': json.dumps({"session": resp.get("Session")})
    }

def is_valid_phone_number(phone_number: phonenumbers.PhoneNumber) -> bool:
    return phonenumbers.is_possible_number(phone_number) \
        and phonenumbers.is_valid_number(phone_number)


def normalize_phone_number(phone_number: phonenumbers.PhoneNumber) -> str:
    return phonenumbers.format_number(phone_number, phonenumbers.PhoneNumberFormat.E164)
