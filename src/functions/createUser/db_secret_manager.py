import rds_config
import boto3
import json
from collections import namedtuple
from botocore.exceptions import ClientError

DB_Secrets = namedtuple("DB_Secrets", ["host", "username", "password", "db_name"]) 

def get_secrets():

    secret_name = "rds!db-1d3f415b-860c-48f3-b6d4-a74c477772eb"
    region_name = "us-east-1"

    # Create a Secrets Manager client
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        secrets_json = client.get_secret_value(SecretId=secret_name)
        print(secrets_json)
        get_secret_value_response = json.loads(secrets_json["SecretString"])
    except ClientError as e:
        # For a list of exceptions thrown, see
        # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
        raise e

    # Decrypts secret using the associated KMS key.
    username = get_secret_value_response['username']
    password = get_secret_value_response['password']
    rds_host = rds_config.db_host
    db_name = rds_config.db_name

    return DB_Secrets(rds_host, username, password, db_name)

