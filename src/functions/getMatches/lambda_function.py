import json


def lambda_handler(event, context):
    s3_links = ['https://album70.s3.amazonaws.com/74.png',
                'https://album70.s3.amazonaws.com/75.png',
                'https://album70.s3.amazonaws.com/76.png']

    payload = {'match_links': s3_links}

    return {
        'statusCode': 200,
        'body': json.dumps(payload)
    }
