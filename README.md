# clik
Application for managing albums and using Rekognition for facial recognition

# Installation
1) Create virtual environment: `python3 -m venv env`
2) Activate virtual environment: `source env/bin/activate`
3) Install dependencies: `pip install -r requirements.txt`
4) Install AWS CLI and configure CLI with valid AWS credentials
5) `pip install --editable .`

# CLI
1) Activate virtual environment: `source env/bin/activate`
2) Navigate to the cli directory: `cd cli`
3) Run cli command

Available commands:
1) Create album
 - `python3 clik_cli.py -c createAlbum -e {event_id} -n {album name}`
2) Upload photo to album
 - `python3 clik_cli.py -c uploadAlbum -a {album_id} -p {album path} --access {access_token}`
 - skip face matching, -s flag: `python3 clik_cli.py -c uploadAlbum -a {album_id} -p {album path} --access {access_token} -s`
3) Send mass text
 - `python3 clik_cli.py -c sendMassText -t {text_file_path} --account {twilio_account_sid} --access {twilio_auth_token} -nf {numbers_json_path}`

To check documentation, `python3 clik_cli.py -h`

# Deployment
1) create build directory: `make build`
2) package build and requirements into layer: `make build_layer`
3) runs steps 1 and 2 and then zips the layer: `make package_layer`

# Testing
To run tests: `make test`
Before testing, run `export LDFLAGS="-L/opt/homebrew/opt/libpq/lib"` or add this line to your .bashrc/.zshrc file

# Troubleshooting
- "could not create shared memory segment" postgres error when running tests locally
  - increase shmall size `sudo sysctl -w kern.sysv.shmall=65536`
