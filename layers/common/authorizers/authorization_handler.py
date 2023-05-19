from typing import List

from common.authorizers.authorizer import Authorizer


def handle(authorizers: List[Authorizer]) -> bool:
    return all(authorizer.authorize() for authorizer in authorizers)
