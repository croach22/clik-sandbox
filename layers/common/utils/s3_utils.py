ALBUM_BUCKET = "clikalbumphotos"
ALBUM_COVER_PHOTO_BUCKET = "albumcoverphotos"
PROFILE_PICTURE_BUCKET = "clikprofileimages"


def build_s3_link(bucket: str, key: str) -> str:
    return "https://{}.s3.amazonaws.com/{}".format(bucket, key)


def build_s3_album_link(key: str) -> str:
    return build_s3_link(ALBUM_BUCKET, key)


def build_s3_cover_photo_link(key: str) -> str:
    return build_s3_link(ALBUM_COVER_PHOTO_BUCKET, key)


def build_s3_profile_link(key: str) -> str:
    return build_s3_link(PROFILE_PICTURE_BUCKET, key)


def build_s3_album_key(album_id: int, photo_id: int) -> str:
    return "{}/{}.png".format(album_id, photo_id)
