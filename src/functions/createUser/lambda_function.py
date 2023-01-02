import datetime
import json
import psycopg2
import rds_config
import sys
from user import User
''' TODO >>>> 
1) Manage secrets appropriately
2) Take appropriate inputs and think about API schema 
  a) Separate endpoint for PUT? YES
  b) How strictly to manage schema?
  c) Would an API framework be useful?
3) Santize input
  a) Do I have to do this yet? Maybe... probably pretty easy
4) Would be great to write some tests
5) Remove most of these comments
6) Replace printing with actual logging
'''

rds_host  = rds_config.db_host
username = rds_config.db_username
password = rds_config.db_password
db_name = rds_config.db_name

try:
    print("CONNECTING")
    conn = psycopg2.connect(
        host=rds_host,
        database=db_name,
        user=username,
        password=password,
        )
except Exception as e:
    print("ERROR: Unexpected error: Could not connect to Postgresql instance.")
    print(e)
    sys.exit()

def lambda_handler(event, context):
    print("Creating user...")
    for k, v in event.items():
        print("Event: %s %s" % (k, v))
    user = User(json.loads(event.get("body")))
    
    sql = user.to_insert_string()         
    try:
        cur = conn.cursor()
        cur.execute(sql)
        user_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
    except (Exception, psycopg2.DatabaseError) as error:
        print("Unable to create user, e=%s" % error)
        return {
            'statusCode': 500,
            'body': json.dumps('Server failed to create user')
        }
        
             
    return {
        'statusCode': 200,
        'body': json.dumps('User %s successfully created' % user_id)
    }

