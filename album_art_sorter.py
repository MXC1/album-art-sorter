import sys
import os
import logging
from show_image_grid import calculate_grid, generate_final_image
from download_album_images import download_album_images
from get_album_urls_spotify import get_album_urls
from load_and_sort_images import load_and_sort_images

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_number_of_images(image_dir='album_images'):
    """Return the number of images in the specified directory."""
    try:
        return len([name for name in os.listdir(image_dir) if os.path.isfile(os.path.join(image_dir, name))])
    except FileNotFoundError:
        return 0
    
if __name__ == "__main__":
    # Only run download if '--refresh' is present in the command
    if "--refresh" in sys.argv:
        urls = get_album_urls()
        download_album_images(urls)

    cols, rows, thumb_size = calculate_grid(get_number_of_images())
    sorted_images = load_and_sort_images(cols)
    generate_final_image(sorted_images, 4961, 7016, cols, rows, thumb_size)
