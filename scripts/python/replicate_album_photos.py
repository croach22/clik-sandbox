import boto3
from common.utils.s3_utils import ALBUM_BUCKET, ALBUM_COVER_PHOTO_BUCKET

s3_client = boto3.client('s3')

num_succ = 0
num_fail = 0

for bucket in s3_client.list_buckets().get('Buckets'):
    bucket_name = bucket.get('Name')
    if bucket_name.startswith('album') and bucket_name != ALBUM_COVER_PHOTO_BUCKET:
        objects = s3_client.list_objects(Bucket=bucket_name)
        for c in objects.get('Contents', []):
            key = c.get('Key')
            if not key:
                continue
            destination_key = bucket_name.lstrip('album') + '/' + key
            destination_bucket = ALBUM_BUCKET

            copy_source = {
                'Bucket': bucket_name,
                'Key': key
            }
            try:
                s3_client.copy_object(
                    CopySource=copy_source,
                    Bucket=destination_bucket,
                    Key=destination_key
                )
                num_succ += 1
                if num_succ % 10 == 0:
                    print("Check-in: num_succ=%s, num_fail=%s" % (num_succ, num_fail))
            except Exception as e:
                print("Unable to copy: %s" % copy_source)
                num_fail += 1

print("DONE. num_succ=%s, num_fail=%s" % (num_succ, num_fail))

