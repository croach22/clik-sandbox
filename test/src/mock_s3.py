import unittest

import boto3
from moto import mock_s3

bucket_list = ['albumcoverphotos', 'albumphotos', 'clikprofileimages']


class MockS3(unittest.TestCase):

    def setUp(self):
        self.mock_s3 = mock_s3()
        self.mock_s3.start()
        self.s3_client = boto3.client("s3")
        self.create_buckets()

    def tearDown(self):
        self.mock_s3.stop()

    def create_buckets(self):
        for bucket in bucket_list:
            self.create_bucket(bucket)

    def create_bucket(self, Bucket):
        response = self.s3_client.create_bucket(Bucket=Bucket)
        return response

    def list_buckets(self):
        """Returns a list of bucket names."""
        response = self.s3_client.list_buckets()
        return [bucket["Name"] for bucket in response["Buckets"]]

    def list_objects(self, bucket_name, prefix):
        """Returns a list all objects with specified prefix."""
        response = self.s3_client.list_objects(
            Bucket=bucket_name,
            Prefix=prefix,
        )
        return [object["Key"] for object in response["Contents"]]

    def test_class(self):
        assert set(self.list_buckets()) == set(bucket_list)
