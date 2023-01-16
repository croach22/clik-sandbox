
def upload_album(path_arg, album_id_arg):
    path = path_arg[0]
    album_id = album_id_arg[0] if album_id_arg else None

    print(path, album_id)
