# clik
Application for managing albums and using Rekognition for facial recognition

# Installation
1) Create virtual environment: `python3 -m venv env`
2) Activate virtual environment: `source env/bin/activate`
3) Install dependencies: `pip install -r requirements.txt`

# CLI
1) Activate virtual environment: `source env/bin/activate`
2) Navigate to the cli directory: `cd src/cli`
3) Run cli command

Available commands:
1) Create album
 - `python3 clik_cli.py -c createAlbum -e {event_id} -n {album name}`
2) Upload album
 - `python3 clik_cli.py -c uploadAlbum -a {album_id} -p {album path}`

To check documentation, `python3 clik_cli.py -h`

# Refactoring TODOs
1) Move shared code into common directory
2) Create symlinks for other functions
3) Add simple tests with a lot of mocking for each function