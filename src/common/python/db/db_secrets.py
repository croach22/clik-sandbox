from collections import namedtuple

from db import rds_config
from secrets_manager.secret_manager import get_secrets_json

DB_Secrets = namedtuple("DB_Secrets", ["host", "username", "password", "db_name"])

def get_db_secrets():
    secrets_json = get_secrets_json(rds_config.secret_name, rds_config.region_name)
    # Decrypts secret using the associated KMS key.
    username = secrets_json['username']
    password = secrets_json['password']
    rds_host = rds_config.db_host
    db_name = rds_config.db_name

    return DB_Secrets(rds_host, username, password, db_name)
