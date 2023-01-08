import json
import boto3
from db.db_conn import get_db_conn
import logging
import sys

logger = logging.getLogger()
logger.setLevel(logging.INFO)

try:
    logger.info("CONNECTING")
    conn = get_db_conn()
except Exception as e:
    logger.error("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    logger.error(e)
    sys.exit()
def lambda_handler(event, context):
    # TODO implement
    s3 = boto3.client('s3')
    try:
        data = s3.get_object(Bucket='clikprofileimages', Key='oliver.png')
        contents = data['Body'].read()
    except Exception as e:
        return {
            'statusCode': 500,
            'body': "Failed to retrieve object %s" % e
        }

    return {
        'statusCode': 200,
        'body': json.dumps("Call was successful")
    }