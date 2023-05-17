"""
    Interface for chaining multiple authorizers
    This may prove to be a poor interface if there is a great variety in authorizers
"""


class Authorizer:
    def authorize(self) -> bool:
        pass
