from typing import List

from common.authorizers.authorizer import Authorizer


def handle(access_token: str, authorizers: List[Authorizer]) -> bool:
    return all(authorizer.authorize(access_token) for authorizer in authorizers)
