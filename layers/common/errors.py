import json

UNAUTHORIZED = {
                    'statusCode': 401,
                    'body': json.dumps({'message': 'Unauthorized'})
                }
