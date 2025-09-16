import os
import requests
from get_album_urls_spotify import get_album_urls


IMAGE_DIR = 'album_images'
os.makedirs(IMAGE_DIR, exist_ok=True)

def clear_image_dir(image_dir):
    for filename in os.listdir(image_dir):
        file_path = os.path.join(image_dir, filename)
        if os.path.isfile(file_path):
            os.remove(file_path)


def download_album_images(urls):
    if not urls:
        print("No URLs provided for download.")
        return

    clear_image_dir(IMAGE_DIR)

    for idx, url in enumerate(urls):
        if not url:
            continue
        filename = f"album_{idx}.jpg"
        filepath = os.path.join(IMAGE_DIR, filename)
        try:
            response = requests.get(url)
            response.raise_for_status()
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"Downloaded {filename}")
        except Exception as e:
            print(f"Failed to download {url}: {e}")

if __name__ == "__main__":
    urls = get_album_urls()
    download_album_images(urls)
