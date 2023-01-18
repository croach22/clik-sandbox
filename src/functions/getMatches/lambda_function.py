import json
import boto3
import base64

bucket = 'album70'


def lambda_handler(event, context):
    s3_keys = ['74.png',
               '75.png',
               '76.png']

    s3 = boto3.client('s3')

    images = []
    for key in s3_keys:
        obj = s3.get_object(Bucket=bucket, Key=key)
        enc_obj = base64.b64encode(json.loads(obj['Body'].read()))
        images.append(enc_obj)

    print(images)

    payload = {'match_images': images}

    return {
        'statusCode': 200,
        'body': json.dumps(payload)
    }
