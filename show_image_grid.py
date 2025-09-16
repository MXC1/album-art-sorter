import os
from PIL import Image, ImageTk
import tkinter as tk
import datetime
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

def load_local_images(image_dir='album_images'):
    """Load images from a local directory."""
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

def calculate_grid(images, screen_width, screen_height):
    """Calculate grid layout with max 300x300px thumbnails, minimal border."""
    count = len(images)
    max_thumb_size = 300
    target_w, target_h = screen_width, screen_height
    perfect_fit_candidates = []
    compact_candidates = []
    min_rows = None
    min_cols = None
    # Find all valid grid configs
    for rows in range(1, count + 1):
        if count % rows == 0:
            cols = count // rows
            grid_w = cols * max_thumb_size
            grid_h = rows * max_thumb_size
            if grid_w <= target_w and grid_h <= target_h:
                border_x = target_w - grid_w
                border_y = target_h - grid_h
                diff = abs(border_x - border_y)
                perfect_fit_candidates.append((diff, border_x, border_y, rows, cols))
        # Also collect compact candidates for fallback
        cols = (count + rows - 1) // rows  # ceil division
        grid_w = cols * max_thumb_size
        grid_h = rows * max_thumb_size
        if grid_w <= target_w and grid_h <= target_h:
            if min_rows is None or rows < min_rows or (rows == min_rows and cols < min_cols):
                min_rows = rows
                min_cols = cols
            border_x = target_w - grid_w
            border_y = target_h - grid_h
            diff = abs(border_x - border_y)
            compact_candidates.append((rows, cols, diff, border_x, border_y))
    if perfect_fit_candidates:
        # Pick perfect-fit candidate with smallest border diff
        perfect_fit_candidates.sort()
        diff, border_x, border_y, rows, cols = perfect_fit_candidates[0]
        logging.info(f"Grid: {rows} rows x {cols} cols, thumb size {max_thumb_size}, border_x {border_x}, border_y {border_y}")
        return cols, rows, max_thumb_size
    # Fallback: pick most compact grid with smallest border diff
    fallback = [c for c in compact_candidates if c[0] == min_rows and c[1] == min_cols]
    if fallback:
        fallback.sort(key=lambda x: x[2])
        rows, cols, diff, border_x, border_y = fallback[0]
        logging.info(f"Grid: {rows} rows x {cols} cols, thumb size {max_thumb_size}, border_x {border_x}, border_y {border_y}")
        return cols, rows, max_thumb_size
    # Fallback: use largest possible thumb size that fits
    cols = int(target_w // max_thumb_size)
    cols = max(1, min(cols, count))
    rows = (count + cols - 1) // cols
    thumb_w = target_w // cols
    thumb_h = target_h // rows
    thumb_size = min(thumb_w, thumb_h, max_thumb_size)
    grid_w = cols * thumb_size
    grid_h = rows * thumb_size
    logging.info(f"Grid fallback: {rows} rows x {cols} cols, thumb size {thumb_size}")
    return cols, rows, thumb_size

def create_grid_image(images, cols, rows, thumb_size):
    """Create a large grid image from thumbnails."""
    grid_img = Image.new('RGB', (cols * thumb_size, rows * thumb_size), (0, 0, 0))
    for idx, img in enumerate(images):
        img_resized = img.resize((thumb_size, thumb_size), Image.LANCZOS)
        r, c = divmod(idx, cols)
        grid_img.paste(img_resized, (c * thumb_size, r * thumb_size))
    return grid_img

def resize_with_letterbox(img, window_w, window_h):
    """Resize image to fit window, preserving aspect ratio and adding letterbox if needed."""
    grid_aspect = img.width / img.height
    window_aspect = window_w / window_h
    if grid_aspect > window_aspect:
        new_w = window_w
        new_h = int(window_w / grid_aspect)
    else:
        new_h = window_h
        new_w = int(window_h * grid_aspect)
    resized_img = img.resize((new_w, new_h), Image.LANCZOS)
    final_img = Image.new('RGB', (window_w, window_h), (0, 0, 0))
    paste_x = (window_w - new_w) // 2
    paste_y = (window_h - new_h) // 2
    final_img.paste(resized_img, (paste_x, paste_y))
    return final_img

class ImageGridApp(tk.Tk):
    def __init__(self, images, screen_width=4961, screen_height=7016, window_w=1920, window_h=1080):
        super().__init__()
        self.title("Album Art Grid")
        self.images = images
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.window_w = window_w
        self.window_h = window_h
        self.attributes('-fullscreen', True)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.display_images()

    def on_close(self):
        self.destroy()

    def display_images(self):
        if not self.images:
            tk.Label(self, text="No images to display.").pack()
            return
        cols, rows, thumb_size = calculate_grid(self.images, self.screen_width, self.screen_height)
        grid_img = create_grid_image(self.images, cols, rows, thumb_size)
        final_img = resize_with_letterbox(grid_img, self.window_w, self.window_h)
        tk_img = ImageTk.PhotoImage(final_img)
        label = tk.Label(self, image=tk_img, borderwidth=0, highlightthickness=0)
        label.image = tk_img
        label.pack(fill='both', expand=True)
        self.update_idletasks()

def generate_final_image(images, image_width, image_height):
    cols, rows, thumb_size = calculate_grid(images, image_width, image_height)
    logging.info(f"Generating final image: {rows} rows x {cols} cols, thumb size {thumb_size}")
    grid_img = create_grid_image(images, cols, rows, thumb_size)
    # Add border to ensure exact dimensions
    bordered_img = Image.new('RGB', (image_width, image_height), (0, 0, 0))
    paste_x = (image_width - grid_img.width) // 2
    paste_y = (image_height - grid_img.height) // 2
    logging.info(f"Pasting grid at ({paste_x}, {paste_y}) in final image size {image_width}x{image_height}")
    bordered_img.paste(grid_img, (paste_x, paste_y))
    os.makedirs('grid_images', exist_ok=True)
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    filename = f'grid_images/{timestamp}.png'
    bordered_img.save(filename)
    logging.info(f"Saved grid image to {filename}")
    
def display_resized_image(images, image_width, image_height, window_w, window_h):
    app = ImageGridApp(images, image_width, image_height, window_w, window_h)
    try:
        app.mainloop()
    except KeyboardInterrupt:
        app.on_close()
        print("Window closed by KeyboardInterrupt.")

def show_image_grid(image_dir='album_images', image_width=4961, image_height=7016, window_w=1920, window_h=1080):
    images = load_local_images(image_dir)
    generate_final_image(images, image_width, image_height)
    # display_resized_image(images, image_width, image_height, window_w, window_h)

if __name__ == "__main__":
    show_image_grid()