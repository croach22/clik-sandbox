import base64
import json
from unittest.mock import MagicMock, patch
from functions.createAlbumPhoto.handler import handle


@patch('common.rekognition')
def test_create_album_photo(rekognition):
    conn = MagicMock()
    lambda_client = MagicMock()
    s3_client = MagicMock()

    album_id = 18
    photo_id = 36
    user_id = 54
    image = base64.b64encode(b'abc')
    payload = {'album_id': album_id, 'user_id': user_id, 'image': image}

    with patch('common.db.execute_query', return_value=photo_id) as mock_exec:
        ret = handle(conn, lambda_client, s3_client, payload)
        mock_exec.assert_called_once()

    assert ret.get("statusCode") == 200
    assert json.loads(ret.get("body")) == {'photo_id': photo_id}

    lambda_client.invoke.called_once()
    s3_client.upload_fileobj.called_once()
