import os
from PIL import Image, ImageTk
import tkinter as tk
import datetime

def load_local_images(image_dir='album_images'):
    """Load images from a local directory."""
    images = []
    for filename in sorted(os.listdir(image_dir)):
        filepath = os.path.join(image_dir, filename)
        try:
            img = Image.open(filepath)
            images.append(img)
        except Exception as e:
            print(f"Failed to load {filepath}: {e}")
    return images

def calculate_grid(images, screen_width, screen_height):
    """Calculate grid layout and thumbnail size."""
    count = len(images)
    cols = int((screen_width / screen_height * count) ** 0.5)
    cols = max(1, min(cols, count))
    rows = (count + cols - 1) // cols
    thumb_w = screen_width // cols
    thumb_h = screen_height // rows
    thumb_size = min(thumb_w, thumb_h)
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
    grid_img = create_grid_image(images, cols, rows, thumb_size)
    os.makedirs('grid_images', exist_ok=True)
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    filename = f'grid_images/{timestamp}.png'
    grid_img.save(filename)
    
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
    display_resized_image(images, image_width, image_height, window_w, window_h)

if __name__ == "__main__":
    show_image_grid()