import requests

create_album_url = 'https://xwxa46jk58.execute-api.us-east-1.amazonaws.com/album'


def create_album(event_id, album_name):
    payload = {}
    if event_id:
        payload['event_id'] = event_id
    if album_name:
        payload['name'] = album_name

    resp = requests.post(create_album_url, json=payload)
    print('RESPONSE: %s' % resp.content)
