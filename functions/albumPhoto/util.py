from typing import Tuple

def parse_s3_url(url: str) -> Tuple[int, int]:
    """
    Example: https://album1.s3.amazonaws.com/2.png
      album_id=1
      photo_id=2
    Note: Subject to change if we move to a 1 bucket model
    Returns: tuple of album_id, photo_id
    """
    parts = url.split("/")
    photo_id = int(parts[-1].rstrip(".png"))
    album_id = int(parts[-2].lstrip("album").rstrip(".s3.amazonaws.com"))

    return album_id, photo_id