import cognitojwt
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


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
