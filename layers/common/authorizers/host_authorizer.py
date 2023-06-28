from common.authorizers.authorizer import Authorizer


class HostAuthorizer(Authorizer):
    def __init__(self, cognito_groups: str):
        self.cognito_groups = cognito_groups

    def authorize(self) -> bool:
        return self.cognito_groups and "host" in self.cognito_groups
