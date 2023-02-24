import argparse

from create_album import create_album
from send_mass_text import send_mass_text
from upload_album import upload_album


def build_parser():
    parser = argparse.ArgumentParser(description="CLI for assistance with Clik related tasks")
    parser.add_argument("-a", "--album", type=int, nargs=1, required=False, help="Specify album ID to upload to, "
                                                                                 "if empty a new album will be created")
    parser.add_argument("--access", type=str, nargs=1, required=False, help="Access token for authenticated routes")
    parser.add_argument("--account", type=str, nargs=1, required=False, help="Account sid for twilio")
    parser.add_argument("-c", "--command",
                        type=str,
                        nargs=1,
                        choices=['createAlbum', 'sendMassText', 'uploadAlbum'],
                        required=True,
                        help="Specify command to be processed")
    parser.add_argument("-e", "--event", type=int, nargs=1, required=False, help="Event ID for album")
    parser.add_argument("-n", "--name", type=str, nargs=1, required=False, help="Album name")
    parser.add_argument("-nf", "--numbers-file", type=str, nargs=1, required=False, help="path to file with numbers json")
    parser.add_argument("-p", "--path", type=str, nargs=1, required=False, help="Path to the local directory storing "
                                                                                "photos to upload")
    parser.add_argument("-s", "--skip-matching", action='store_true', help="Pass flag when uploading "
                                                                                          "photos to skip matching")
    parser.add_argument("-t", "--text-file", type=str, nargs=1, required=False, help="Path to text file")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    print(args)
    command = args.command[0]
    if command == 'createAlbum':
        create_album(args.event[0], args.name[0])
    elif command == 'uploadAlbum':
        upload_album(args.path[0], args.album[0], args.access[0], args.skip_matching)
    elif command == 'sendMassText':
        send_mass_text(args.numbers_file[0], args.text_file[0], args.account[0], args.access[0])
    else:
        print("Unable to find command")


if __name__ == "__main__":
    main()
