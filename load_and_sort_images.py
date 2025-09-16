import os
import logging
from PIL import Image
import math
from collections import Counter
import numpy as np
from sklearn.cluster import KMeans

# ---- Metric calculators ----
def calculate_luminosity(img):
    grayscale = img.convert('L')
    return sum(grayscale.getdata()) / (grayscale.width * grayscale.height)

def calculate_hue_1(img):
    hsv = img.convert('HSV')
    h, _, _ = hsv.split()
    return sum(h.getdata()) / (h.width * h.height)

def calculate_hue_2(img):
    hsv = img.convert('HSV')
    h, _, _ = hsv.split()
    hues = list(h.getdata())

    # Convert to unit circle (cos, sin)
    x = sum(math.cos(2 * math.pi * v / 255) for v in hues)
    y = sum(math.sin(2 * math.pi * v / 255) for v in hues)

    # Compute circular mean angle
    angle = math.atan2(y, x)
    hue_deg = (angle * 180 / math.pi) % 360
    return hue_deg


def calculate_hue_3(img):
    hsv = img.convert('HSV')
    h, _, _ = hsv.split()
    hues = list(h.getdata())
    most_common, _ = Counter(hues).most_common(1)[0]
    return most_common * 360 / 255

def calculate_hue_4(img):
    hsv = img.convert('HSV')
    h, s, v = hsv.split()
    hues = list(h.getdata())
    sats = list(s.getdata())
    vals = list(v.getdata())

    weights = [(sv/255) * (vv/255) for sv, vv in zip(sats, vals)]
    if sum(weights) == 0:
        return 0
    x = sum(math.cos(2*math.pi*hue/255) * w for hue, w in zip(hues, weights))
    y = sum(math.sin(2*math.pi*hue/255) * w for hue, w in zip(hues, weights))
    angle = math.atan2(y, x)
    return (angle * 180 / math.pi) % 360


def calculate_hue_5(img, n_colors=2):
    """
    Returns the dominant hue of an image using k-means clustering on the HSV values.
    
    :param img: PIL Image
    :param n_colors: number of clusters to use for palette extraction
    :return: dominant hue in degrees (0-360)
    """
    # Convert to HSV and get pixel data
    hsv = img.convert('HSV')
    pixels = np.array(hsv).reshape(-1, 3)  # each pixel: [H, S, V]
    
    # Filter out very dark or very desaturated pixels (optional, improves results)
    pixels = pixels[(pixels[:,1] > 20) & (pixels[:,2] > 20)]
    if len(pixels) == 0:
        return 0  # fallback if no pixels pass threshold
    
    n_colors = min(n_colors, len(pixels))
    if n_colors == 0:
        return 0  # fallback
    
    # Run k-means
    kmeans = KMeans(n_clusters=n_colors, n_init=10, random_state=42)
    kmeans.fit(pixels)
    
    # Find the cluster with the largest number of pixels
    counts = np.bincount(kmeans.labels_)
    dominant_cluster = np.argmax(counts)
    
    # Get the hue of the cluster centroid
    dominant_hue = kmeans.cluster_centers_[dominant_cluster][0] * 360 / 255
    return dominant_hue


def calculate_saturation(img):
    hsv = img.convert('HSV')
    _, s, _ = hsv.split()
    return sum(s.getdata()) / (s.width * s.height)

def calculate_value(img):
    hsv = img.convert('HSV')
    _, _, v = hsv.split()
    return sum(v.getdata()) / (v.width * v.height)

# ---- Image loading ----
def get_images(image_dir='album_images'):
    """Load images only (no metrics yet)."""
    images = []
    for filename in sorted(os.listdir(image_dir)):
        filepath = os.path.join(image_dir, filename)
        try:
            img = Image.open(filepath)
            images.append(img)
        except Exception as e:
            logging.warning(f"Failed to load {filepath}: {e}")
    logging.info(f"Loaded {len(images)} images from {image_dir}")
    return images

# ---- Metric attachment ----
def attach_metric(images, func):
    """Attach a metric value to each image using the given function."""
    return [(func(img), img) for img in images]

# ---- Sorting ----
def sort_list_by(images, key_func, reverse=False):
    """Sort the whole list by a metric function."""
    return sorted(images, key=lambda x: key_func(x[1]), reverse=reverse)

def sort_rows_by(images, cols, key_func, reverse=False):
    """Sort each row by a metric function."""
    sorted_rows = []
    for i in range(0, len(images), cols):
        row = images[i:i+cols]
        row_sorted = sorted(row, key=lambda x: key_func(x[1]), reverse=reverse)
        sorted_rows.extend(row_sorted)
    return sorted_rows

def sort_columns_by(images, cols, key_func, reverse=False):
    """Sort each column by a metric function."""
    total = len(images)
    rows = (total + cols - 1) // cols  # ceiling division
    sorted_grid = [None] * total
    for c in range(cols):
        column = []
        for r in range(rows):
            idx = r * cols + c
            if idx < total:
                column.append(images[idx])
        column_sorted = sorted(column, key=lambda x: key_func(x[1]), reverse=reverse)
        for r, item in enumerate(column_sorted):
            sorted_grid[r * cols + c] = item
    return sorted_grid

# ---- Orchestration ----
def load_and_sort_images(cols, image_dir='album_images'):
    images = get_images(image_dir)

    images = [(0, img) for img in images]

    images = sort_list_by(images, key_func=calculate_hue_5)

    images = sort_rows_by(images, cols, key_func=calculate_luminosity)

    # images = sort_columns_by(images, cols, key_func=calculate_luminosity, reverse=True)

    print(f"Sorted {len(images)} images by luminosity then hue.")
    return [img for _, img in images]

if __name__ == "__main__":
    sorted_images = load_and_sort_images(cols=10)
    