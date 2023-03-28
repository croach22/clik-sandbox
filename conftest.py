import boto3
import os
import pytest
import sys
from unittest.mock import MagicMock
from moto import mock_s3


# def connect(*args, **kwargs):
#     return MagicMock()
#
#
# module = type(sys)('psycopg2')
# module.connect = connect
# sys.modules['psycopg2'] = module


@pytest.fixture
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"


@pytest.fixture
def s3_client(aws_credentials):
    with mock_s3():
        conn = boto3.client("s3", region_name="us-east-1")
        yield conn
