import sys
from show_image_grid import generate_final_image
from download_album_images import download_album_images
from get_album_urls_spotify import get_album_urls
from load_and_sort_images import load_and_sort_images

if __name__ == "__main__":
    # Only run download if '--refresh' is present in the command
    if "--refresh" in sys.argv:
        urls = get_album_urls()
        download_album_images(urls)

    sorted_images = load_and_sort_images()
    generate_final_image(sorted_images, 4961, 7016)
