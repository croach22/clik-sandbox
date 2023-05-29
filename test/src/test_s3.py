import unittest

import boto3
from common.utils.s3_utils import ALBUM_BUCKET, ALBUM_COVER_PHOTO_BUCKET, PROFILE_PICTURE_BUCKET

bucket_list = [ALBUM_BUCKET, ALBUM_COVER_PHOTO_BUCKET, PROFILE_PICTURE_BUCKET]


class TestS3(unittest.TestCase):
    def get_s3_client(self):
        client = boto3.client("s3")
        self.setup_buckets(client)
        return client

    def setup_buckets(self, client):
        for bucket in bucket_list:
            self.create_bucket(client, bucket)

    def create_bucket(self, client, Bucket):
        response = client.create_bucket(Bucket=Bucket)
        return response

    def list_buckets(self, client):
        """Returns a list of bucket names."""
        response = client.list_buckets()
        return [bucket["Name"] for bucket in response.get("Buckets", [])]

    def list_objects(self, client, bucket_name):
        """Returns a list all objects"""
        response = client.list_objects(
            Bucket=bucket_name
        )
        return [object["Key"] for object in response.get("Contents", [])]
