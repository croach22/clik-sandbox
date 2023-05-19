"""
    Interface to support chaining multiple authorizers together
"""


class Authorizer:
    def authorize(self) -> bool:
        pass
