import argparse

from upload_album import upload_album


def build_parser():
    parser = argparse.ArgumentParser(description="CLI for assistance with Clik related tasks")
    parser.add_argument("-a", "--album", type=int, nargs=1, required=False, help="Specify album ID to upload to, "
                                                                                 "if empty a new album will be created")
    parser.add_argument("-p", "--path", type=str, nargs=1, required=True, help="Path to the local directory storing "
                                                                               "photos to upload")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    print(args)
    upload_album(args.path, args.album)


if __name__ == "__main__":
    main()
