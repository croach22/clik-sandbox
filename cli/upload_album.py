import requests
import os
import sys
import base64
import json
import time

accepted_extensions = ('.jpg', '.jpeg', '.png')
create_album_photo_url = 'https://xwxa46jk58.execute-api.us-east-1.amazonaws.com/2/albumphoto'


def upload_album(path: str, album_id: int, access_token: str, skip_matching: bool):
    print("TIME_DEBUG, START")
    start = time.time()
    if not os.path.isdir(path):
        print("ERROR: Path is not a directory")
        sys.exit(1)


    for file in os.listdir(path):
        filename = os.path.join(path, file)
        if not os.path.isfile(filename) or not filename.endswith(accepted_extensions):
            print("Skipping %s" % filename)
            continue

        f = open(filename, 'rb')
        b = base64.b64encode(f.read()).decode('utf-8')
        print("TIME_DEBUG, ENCODED, %s" % (time.time() - start))
        payload = {'album_id': album_id, 'image': b, 'skip_matching': skip_matching}
        headers = {'content-type': 'application/json', 'Authorization': access_token}

        resp = requests.post(create_album_photo_url, json=payload, headers=headers)
        print("%s UPLOAD, RESPONSE: %s" % (filename, resp.content))
        print("TIME_DEBUG, DONE, %s" % (time.time() - start))

