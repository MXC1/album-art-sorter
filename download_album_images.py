import os
import requests
from get_album_urls_spotify import get_album_urls

IMAGE_DIR = 'album_images'
os.makedirs(IMAGE_DIR, exist_ok=True)

def download_album_images(urls):
    if not urls:
        print("No URLs provided for download.")
        return

    for idx, url in enumerate(urls):
        if not url:
            continue
        filename = f"album_{idx}.jpg"
        filepath = os.path.join(IMAGE_DIR, filename)
        if os.path.exists(filepath):
            print(f"Skipping {filename}, already exists.")
            continue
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
