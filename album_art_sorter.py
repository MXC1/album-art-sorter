from show_image_grid import show_image_grid
from download_album_images import download_album_images
from get_album_urls_spotify import get_album_urls

if __name__ == "__main__":
    urls = get_album_urls()
    download_album_images(urls)
    show_image_grid()
