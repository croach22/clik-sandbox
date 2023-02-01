import requests
import os
import sys
import base64

accepted_extensions = ('.jpg', '.jpeg', '.png')
create_album_photo_url = 'https://xwxa46jk58.execute-api.us-east-1.amazonaws.com/albumphoto'


def upload_album(path, album_id):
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
        payload = {'album_id': album_id, 'image': b}

        resp = requests.post(create_album_photo_url, json=payload)
        print("%s UPLOAD, RESPONSE: %s" % (filename, resp.content))
