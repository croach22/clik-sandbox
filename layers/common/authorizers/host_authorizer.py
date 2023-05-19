from common.authorizers.authorizer import Authorizer


class HostAuthorizer(Authorizer):

    def __init__(self, cognito_groups: str):
        self.cognito_groups = cognito_groups

    def authorize(self) -> bool:
        return 'host' in self.cognito_groups
