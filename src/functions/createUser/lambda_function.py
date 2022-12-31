import datetime
import json
import psycopg2
import rds_config
import sys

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
    
    timestamp = datetime.datetime.now()
    sql = """INSERT INTO users (first_name, last_name, email, user_type_id, created_time)
         VALUES('Phil', 'Zhang', 'chowda.com', 1, TIMESTAMP '%s') RETURNING id;""" % timestamp
         
    try:
        # create a new cursor
        cur = conn.cursor()
        # execute the INSERT statement
        print("EXECUTING")
        cur.execute(sql)
        # get the generated id back
        print("FETCHING")
        user_id = cur.fetchone()[0]
        # commit the changes to the database
        print("COMMITTING")
        conn.commit()
        # close communication with the database
        print("CLOSING")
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
