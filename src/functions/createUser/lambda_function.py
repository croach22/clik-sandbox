import json
import psycopg2
import sys
from src.common.python.db.db_secrets import get_db_secrets
from user import User
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)
''' TODO >>>> 
1) Improve database model
  a) ORM like sqlAlchemy
  b) Santize input?
  c) jsonschema input validation?
2) Would be great to write some tests. I feel like SqlAlchemy would also make this easier
'''

db_config = get_db_secrets()

try:
    logger.info("CONNECTING")
    conn = psycopg2.connect(
        host=db_config.host,
        database=db_config.db_name,
        user=db_config.username,
        password=db_config.password,
        )
except Exception as e:
    logger.error("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    logger.error(e)
    sys.exit()

def lambda_handler(event, context):
    logger.info("Creating user...")
    user = User(json.loads(event.get("body")))
    
    sql = user.to_insert_string()         
    try:
        cur = conn.cursor()
        cur.execute(sql)
        user_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        logger.info("Unable to create user, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create user')
        }
        
             
    return {
        'statusCode': 200,
        'body': json.dumps('User %s successfully created' % user_id)
    }

