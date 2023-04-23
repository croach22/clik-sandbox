import boto3
from botocore.exceptions import ClientError


def create_collection(collection_id):
    client = boto3.client('rekognition')

    # Create a collection
    print('Creating collection:' + collection_id)
    response = client.create_collection(CollectionId=collection_id)
    print('Collection ARN: ' + response['CollectionArn'])
    print('Status code: ' + str(response['StatusCode']))
    print('Done...')


def describe_collection(collection_id):
    print('Attempting to describe collection ' + collection_id)
    client = boto3.client('rekognition')

    try:
        response = client.describe_collection(CollectionId=collection_id)
        print("Collection Arn: " + response['CollectionARN'])
        print("Face Count: " + str(response['FaceCount']))
        print("Face Model Version: " + response['FaceModelVersion'])
        print("Timestamp: " + str(response['CreationTimestamp']))


    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            print('The collection ' + collection_id + ' was not found ')
        else:
            print('Error other than Not Found occurred: ' + e.response['Error']['Message'])
    print('Done...')


def add_faces_to_collection(bucket, photo, collection_id):
    client = boto3.client('rekognition')

    response = client.index_faces(CollectionId=collection_id,
                                  Image={'S3Object': {'Bucket': bucket, 'Name': photo}},
                                  ExternalImageId=photo,
                                  MaxFaces=1,
                                  QualityFilter="AUTO",
                                  DetectionAttributes=['ALL'])

    print('Results for ' + photo)
    print('Faces indexed:')
    for faceRecord in response['FaceRecords']:
        print('  Face ID: ' + faceRecord['Face']['FaceId'])
        print('  Location: {}'.format(faceRecord['Face']['BoundingBox']))

    print('Faces not indexed:')
    for unindexedFace in response['UnindexedFaces']:
        print(' Location: {}'.format(unindexedFace['FaceDetail']['BoundingBox']))
        print(' Reasons:')
        for reason in unindexedFace['Reasons']:
            print('   ' + reason)
    return len(response['FaceRecords'])


def search_collection(collection_id, bucket, s3_key):
    client = boto3.client('rekognition')

    response = client.search_faces_by_image(CollectionId=collection_id,
                                            Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}},
                                            FaceMatchThreshold=70,
                                            MaxFaces=20
                                            )

    face_matches = response['FaceMatches']
    print('Found %s face matches' % len(face_matches))
    for match in face_matches:
        face_id = match['Face']['FaceId']
        match_confidence = match['Similarity']
        print(face_id, match_confidence)


def search_collection_by_face_id(collection_id, face_id):
    client = boto3.client('rekognition')

    response = client.search_faces(CollectionId=collection_id,
                                   FaceId=face_id,
                                   FaceMatchThreshold=70,
                                   MaxFaces=20
                                   )

    face_matches = response['FaceMatches']
    print('Found %s face matches' % len(face_matches))
    for match in face_matches:
        face_id = match['Face']['FaceId']
        match_confidence = match['Similarity']
        external_id = match['Face']['ExternalImageId']
        if external_id:
            print(face_id, match_confidence, external_id)
        else:
            print(face_id, match_confidence)


def delete_face_in_collection(collection_id, bucket, s3_key, s3_range_to_delete=[], face_id=None):
    client = boto3.client('rekognition')
    s3 = boto3.client('s3')

    if not face_id:
        resp = client.index_faces(CollectionId=collection_id,
                                  Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}},
                                  MaxFaces=1,
                                  QualityFilter="AUTO",
                                  DetectionAttributes=['ALL'])
        face_id = resp['FaceRecords'][0]['Face']['FaceId']

    resp = client.search_faces(CollectionId=collection_id,
                               FaceId=face_id,
                               FaceMatchThreshold=70,
                               MaxFaces=4000)

    print(len(resp['FaceMatches']))
    exit()

    faces_del = 0
    objs_del = 0
    for fm in resp['FaceMatches']:
        if fm['Face'].get('ExternalImageId'):
            try:
                external_id = fm['Face']['ExternalImageId']
                bucket, key = external_id.split(':')
                cutoff = int(key.split('.')[0])
                face_id_to_delete = fm['Face']['FaceId']
                if cutoff > 1100:
                    client.delete_faces(CollectionId=collection_id, FaceIds=[face_id_to_delete])
                    faces_del += 1
            except Exception as e:
                print('Exception: %s' % e)

    objs_del = 0
    for n in s3_range_to_delete:
        k = str(n) + '.png'
        try:
            resp = s3.delete_object(
                Bucket=bucket,
                Key=k
            )
            objs_del += 1
            print(resp)
        except Exception as e:
            print('Exception: %s' % e)

    print('Num face matches: %s, objs_del=%s' % (len(resp['FaceMatches']), objs_del))

    return


def detect_faces(collection_id, bucket, keys):
    client = boto3.client('rekognition')

    for k in keys:
        try:
            response = client.detect_faces(Image={'S3Object': {'Bucket': bucket, 'Name': k}})

            face_matches = response['FaceDetails']
            print('Found %s face for %s' % (len(face_matches), k))
        except Exception as e:
            print("Can't process %s, %s" % (k, e))


def main():
    profile_collection_id = 'profilecollection'
    album_collection_id = 'albumphotocollection'
    bucket = 'album76'
    photo = '4414.png'

    # create_collection(album_collection_id)
    # describe_collection(profile_collection_id)
    # describe_collection(album_collection_id)
    # search_collection_by_face_id(profile_collection_id, '4ecd51a0-db85-449d-9903-b35cef38cb60')
    # describe_collection(profile_collection_id)
    # delete_face_in_collection(profile_collection_id, bucket, photo, s3_range_to_delete=range(1101, 2059), face_id='a032b593-5432-40c3-8b05-d679c8618f2e')
    # delete_face_in_collection(profile_collection_id, bucket, photo, face_id='99c1d47a-06dd-43ae-a9e9-88494ee94ea0')

    detect_faces(profile_collection_id, bucket='clikprofileimages', keys=["1429.png", "1431.png", "1433.png"])
    # detect_faces(profile_collection_id, bucket='clikprofileimages', keys=map(lambda n: str(n) + '.png', range(600, 650)))


if __name__ == "__main__":
    main()
