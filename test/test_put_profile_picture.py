import base64
from unittest.mock import MagicMock, patch
from functions.putProfilePicture.handler import handle

@patch('common.rekognition')
def test_put_profile_picture(rekognition):
    conn = MagicMock()
    lambda_client = MagicMock()
    rekognition_client = MagicMock()
    s3_client = MagicMock()

    sub = '32ldkj34'
    profile_image = base64.b64encode(b'abc')

    ret = handle(conn, lambda_client, rekognition_client, s3_client, sub, profile_image)

    # Fail because no valid rekognition response
    # TODO::Build out rekognition client + mock client
    assert ret.get("statusCode") == 400
    assert ret.get("body") == '"Not enough faces in image"'
