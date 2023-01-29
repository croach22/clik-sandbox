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
    rekognition = boto3.client('rekognition')

    response = rekognition.search_faces_by_image(CollectionId=collection_id,
                                                 Image={'S3Object': {'Bucket': bucket, 'Name': s3_key}},
                                                 FaceMatchThreshold=0.7,
                                                 MaxFaces=20
                                                 )

    face_matches = response['FaceMatches']
    print('Found %s face matches' % len(face_matches))
    for match in face_matches:
        face_id = match['Face']['FaceId']
        match_confidence = match['Face']['Confidence']
        print(face_id, match_confidence)
def main():
    profile_collection_id = 'profilecollection'
    album_collection_id = 'albumphotocollection'
    bucket = 'album70'
    photo = '152.png'

    # create_collection(album_collection_id)
    #describe_collection(album_collection_id)
    search_collection(profile_collection_id, bucket, photo)
    #describe_collection(profile_collection_id)


if __name__ == "__main__":
    main()
