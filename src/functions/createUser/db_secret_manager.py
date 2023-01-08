import rds_config
import boto3
import json
from collections import namedtuple
from botocore.exceptions import ClientError

DB_Secrets = namedtuple("DB_Secrets", ["host", "username", "password", "db_name"]) 

def get_secrets_json(secret_name, region_name):

    # Create a Secrets Manager client
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        secrets_json = client.get_secret_value(SecretId=secret_name)
        get_secret_value_response = json.loads(secrets_json["SecretString"])
    except ClientError as e:
        # For a list of exceptions thrown, see
        # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
        raise e
