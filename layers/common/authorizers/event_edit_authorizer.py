from common import db
from common.access_level import AccessLevel
from common.authorizers.authorizer import Authorizer
from common.event_registration import get_access_by_user_and_event
from common.database_models.user import select_by_sub


class EventEditAuthorizer(Authorizer):
    def __init__(self, db_conn, event_id: int, sub: str):
        self.db_conn = db_conn
        self.event_id = event_id
        self.sub = sub

    def authorize(self) -> bool:
        # Select user_id from db
        sql = select_by_sub(self.sub)
        user_id = db.execute_query(self.db_conn, sql)

        # Retrieve event registration
        query = get_access_by_user_and_event(user_id, self.event_id)
        access_level = db.execute_sanitized_query(
            self.db_conn, query, fetch=db.FetchMethod.ONE
        )

        # Check if user has edit access
        return bool(access_level and access_level == AccessLevel.EDIT.value)
