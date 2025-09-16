from show_image_grid import show_image_grid
from spotify_client_oauth import get_album_names

if __name__ == "__main__":
    album_urls = get_album_names()
    show_image_grid(album_urls)
