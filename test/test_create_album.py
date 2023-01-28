from unittest.mock import MagicMock

from src.functions.createAlbum.lambda_function import handle
from test.s3 import MyS3Client



def test_create_album():
    conn = MagicMock()
    s3_client = MyS3Client()

    ret = handle(conn, s3_client, "toastyAlbum", 2)

    assert ret.get("statusCode") == 200