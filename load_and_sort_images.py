import os
from PIL import Image
import logging

def calculate_luminosity(img):
    """Calculate average luminosity of an image."""
    # Convert to grayscale and get mean pixel value
    grayscale = img.convert('L')
    stat = grayscale.getextrema()
    return sum(grayscale.getdata()) / (grayscale.width * grayscale.height)


def load_and_sort_images(image_dir='album_images'):
    """Load images and sort by luminosity (darkest to brightest)."""
    images = []
    luminosities = []
    for filename in sorted(os.listdir(image_dir)):
        filepath = os.path.join(image_dir, filename)
        try:
            img = Image.open(filepath)
            lum = calculate_luminosity(img)
            images.append((lum, img))
            luminosities.append(lum)
        except Exception as e:
            logging.warning(f"Failed to load {filepath}: {e}")
    logging.info(f"Loaded {len(images)} images from {image_dir}")
    # Sort by luminosity
    images_sorted = [img for lum, img in sorted(images, key=lambda x: x[0], reverse=True)]
    print(f"Sorted {len(images_sorted)} images by luminosity.")
    return images_sorted

if __name__ == "__main__":
    sorted_images = load_and_sort_images()
