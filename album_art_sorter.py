from spotify_client_oauth import get_album_names

if __name__ == "__main__":
    album_names = get_album_names()
    for name in album_names:
        print(name)
