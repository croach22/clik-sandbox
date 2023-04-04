import boto3
import requests

AUTOTONE_URL = 'https://image.adobe.io/lrService/autoTone'

def get_presigned_url(bucket, key):
    s3 = boto3.client('s3')
    url = s3.generate_presigned_url('get_object', Params={'Bucket': bucket, 'Key': key})
    return url

# NOTE: Can use same boto call with 'put_object' instead
def post_presigned_url(bucket, key):
    s3 = boto3.client('s3')
    url = s3.generate_presigned_url('put_object', Params={'Bucket': bucket, 'Key': key})
    return url

def autotone_image(get_url, post_url):
    headers = {
        'Content-Type': 'application/json',
        'x-api-key': 'cb1b03311f4242ddac4fa9f1f276f854',
        'Authorization': 'Bearer eyJhbGciOiJSUzI1NiIsIng1dSI6Imltc19uYTEta2V5LWF0LTEuY2VyIiwia2lkIjoiaW1zX25hMS1rZXktYXQtMSIsIml0dCI6ImF0In0.eyJpZCI6IjE2ODAxMzMwMTMxMjVfNGVmMWM0ODItZmNhYS00NGRmLThlMTUtY2Y0OWQyMDU0YmIyX3VlMSIsInR5cGUiOiJhY2Nlc3NfdG9rZW4iLCJjbGllbnRfaWQiOiJjYjFiMDMzMTFmNDI0MmRkYWM0ZmE5ZjFmMjc2Zjg1NCIsInVzZXJfaWQiOiI4NDBBMkE5NzY0MjEwRTBEMEE0OTVFQUNAdGVjaGFjY3QuYWRvYmUuY29tIiwiYXMiOiJpbXMtbmExIiwiYWFfaWQiOiI4NDBBMkE5NzY0MjEwRTBEMEE0OTVFQUNAdGVjaGFjY3QuYWRvYmUuY29tIiwiY3RwIjozLCJmZyI6IlhLRElRSkxYRlBONTRQNEtHTVFWWkhRQUZZPT09PT09IiwibW9pIjoiNDg5MDY4OWEiLCJleHBpcmVzX2luIjoiODY0MDAwMDAiLCJzY29wZSI6Im9wZW5pZCxBZG9iZUlELHJlYWRfb3JnYW5pemF0aW9ucyIsImNyZWF0ZWRfYXQiOiIxNjgwMTMzMDEzMTI1In0.RpAXOjYxbTNhBRbZbLYwebi4sIhD4abvJCEX6k-xTQPe7S0skyQb3d4GjNcjqA6xz_GjkEUUhcR5FQeB0D3i12LwwSn4XcV-ol2mMgzzi03MgCJDQoNUX1jTMSzo2bD48lG5YE8v75BrA6nh_RapqFFohz2UKAjDyvDBy7DL6fL7dNFa1-XGF537IH2Pn7YrY88DP_mBal_vHngOM3MG4DvyWsEmM7sLA3ocEdSMu-5ObWxZ74oofLWHCwe29Y4lMO3NNJNtYq13hlaOX7-J9bBwX4qGZUx-rK7oU91tM3C1pa5QzEmu8O9Sg3FZrTf54DFk_mTTB3d_Yo-JKmdDrw'
    }

    data = {
        'inputs': {
            'href': get_url,
            'storage': 'external'
        },
        'outputs': [
            {
                'href': post_url,
                'type': 'image/png',
                'storage': 'external'
            }
        ]
    }

    resp = requests.post(AUTOTONE_URL, json=data, headers=headers)
    print(resp)

def autotone_image_duo(get_url, get_url2, post_url, post_url2):
    headers = {
        'Content-Type': 'application/json',
        'x-api-key': 'cb1b03311f4242ddac4fa9f1f276f854',
        'Authorization': 'Bearer eyJhbGciOiJSUzI1NiIsIng1dSI6Imltc19uYTEta2V5LWF0LTEuY2VyIiwia2lkIjoiaW1zX25hMS1rZXktYXQtMSIsIml0dCI6ImF0In0.eyJpZCI6IjE2ODAxMzMwMTMxMjVfNGVmMWM0ODItZmNhYS00NGRmLThlMTUtY2Y0OWQyMDU0YmIyX3VlMSIsInR5cGUiOiJhY2Nlc3NfdG9rZW4iLCJjbGllbnRfaWQiOiJjYjFiMDMzMTFmNDI0MmRkYWM0ZmE5ZjFmMjc2Zjg1NCIsInVzZXJfaWQiOiI4NDBBMkE5NzY0MjEwRTBEMEE0OTVFQUNAdGVjaGFjY3QuYWRvYmUuY29tIiwiYXMiOiJpbXMtbmExIiwiYWFfaWQiOiI4NDBBMkE5NzY0MjEwRTBEMEE0OTVFQUNAdGVjaGFjY3QuYWRvYmUuY29tIiwiY3RwIjozLCJmZyI6IlhLRElRSkxYRlBONTRQNEtHTVFWWkhRQUZZPT09PT09IiwibW9pIjoiNDg5MDY4OWEiLCJleHBpcmVzX2luIjoiODY0MDAwMDAiLCJzY29wZSI6Im9wZW5pZCxBZG9iZUlELHJlYWRfb3JnYW5pemF0aW9ucyIsImNyZWF0ZWRfYXQiOiIxNjgwMTMzMDEzMTI1In0.RpAXOjYxbTNhBRbZbLYwebi4sIhD4abvJCEX6k-xTQPe7S0skyQb3d4GjNcjqA6xz_GjkEUUhcR5FQeB0D3i12LwwSn4XcV-ol2mMgzzi03MgCJDQoNUX1jTMSzo2bD48lG5YE8v75BrA6nh_RapqFFohz2UKAjDyvDBy7DL6fL7dNFa1-XGF537IH2Pn7YrY88DP_mBal_vHngOM3MG4DvyWsEmM7sLA3ocEdSMu-5ObWxZ74oofLWHCwe29Y4lMO3NNJNtYq13hlaOX7-J9bBwX4qGZUx-rK7oU91tM3C1pa5QzEmu8O9Sg3FZrTf54DFk_mTTB3d_Yo-JKmdDrw'
    }

    data = {
        'inputs': [
            {
                'href': get_url,
                'storage': 'external'
            },
            {
                'href': get_url2,
                'storage': 'external'
            }
        ],
        'outputs': [
            {
                'href': post_url,
                'type': 'image/png',
                'storage': 'external'
            },
            {
                'href': post_url2,
                'type': 'image/png',
                'storage': 'external'
            },
        ]
    }

    resp = requests.post(AUTOTONE_URL, json=data, headers=headers)
    print(resp)


def main():
    bucket = 'album70'
    get_key = '186.png'
    get_key2 = '189.png'
    post_key = 'reed_testing_2.png'
    post_key2 = 'reed_testing_3.png'
    get_url = get_presigned_url(bucket, get_key)
    get_url2 = get_presigned_url(bucket, get_key2)
    post_url = post_presigned_url(bucket, post_key)
    post_url2 = post_presigned_url(bucket, post_key2)
    print('GET: %s' % get_url)
    print('GET2: %s' % get_url2)
    print('POST: %s' % post_url)
    print('POST2: %s' % post_url2)
    autotone_image_duo(get_url, get_url2, post_url, post_url2)

if __name__ == "__main__":
    main()
