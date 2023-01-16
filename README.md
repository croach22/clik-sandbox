# clik
Application for managing albums and using Rekognition for facial recognition

# Upload TODO
1) Update DB schema to reflect necessary changes  ✅ 
2) Validate that rekognize + lambda works the way we think and have a viable scheme ✅ 
3) Update put profile picture to write to the collection  ✅ 
   a) Where should the collection id live? Probably code is fine for now  ✅ 
4) Script that reads a local directory and writes the content to s3
   a) create event (SQL) ✅ 
   b) createAlbum (Lambda), need to create an s3 bucket here too ✅ 
   c) uploadAlbum (Script) that calls createAlbum and then uploadPhoto. Inputs: Event ID, album name, local directory
   d) uploadPhoto (Lambda) ✅ 
       * writes photo to s3
       * does matching with rekognize SearchFacesByImage
       * write result back to database
5) Make createAlbum and uploadPhoto available to API Gateway 

# Installation
1) Create virtual environment: `python3 -m venv env`

# CLI
1) Activate virtual environment: `source env/bin/activate`



