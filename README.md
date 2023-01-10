# clik
Application for managing albums and using Rekognition for facial recognition

# Upload TODO
1) Script that reads a local directory and writes the content to s3
2) Call AWS rekognize SearchFacesByImage on those uploaded images and the profile picture collection
3) After verifying this is working, need to figure out how to get all of this information in the DB correctly
   a) Update DB schema
   b) Update lambdas to update DB appropriately
