import psycopg2
from db.db_secrets import get_db_secrets

def get_db_conn():
    db_config = get_db_secrets()

    conn = psycopg2.connect(
        host=db_config.host,
        database=db_config.db_name,
        user=db_config.username,
        password=db_config.password,
        )
    return conn