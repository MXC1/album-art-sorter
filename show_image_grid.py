import os
from PIL import Image, ImageTk
import tkinter as tk

def load_local_images(image_dir='album_images'):
    images = []
    for filename in sorted(os.listdir(image_dir)):
        filepath = os.path.join(image_dir, filename)
        try:
            img = Image.open(filepath)
            images.append(img)
        except Exception as e:
            print(f"Failed to load {filepath}: {e}")
    return images

class ImageGridApp(tk.Tk):
    def __init__(self, images):
        super().__init__()
        self.title("Album Art Grid")
        self.images = images
        self.screen_width = 630
        self.screen_height = 891
        # self.attributes('-fullscreen', True)
        self.display_images()

    def display_images(self):
        if not self.images:
            tk.Label(self, text="No images to display.").pack()
            return
        count = len(self.images)
        # Try to make grid as square as possible
        cols = int((self.screen_width / self.screen_height * count) ** 0.5)
        cols = max(1, min(cols, count))
        rows = (count + cols - 1) // cols
        # Calculate max thumbnail size to fit all images
        # Calculate exact cell size
        thumb_w = self.screen_width // cols
        thumb_h = self.screen_height // rows
        thumb_size = min(thumb_w, thumb_h)

        for idx, img in enumerate(self.images):
            # Force resize to exact square (no aspect preserve)
            img_resized = img.resize((thumb_size, thumb_size), Image.LANCZOS)
            tk_img = ImageTk.PhotoImage(img_resized)

            label = tk.Label(self, image=tk_img, borderwidth=0, highlightthickness=0)
            label.image = tk_img
            r, c = divmod(idx, cols)
            label.grid(row=r, column=c, padx=0, pady=0, sticky="nsew")

        self.update_idletasks()

def show_image_grid(image_dir='album_images'):
    images = load_local_images(image_dir)
    app = ImageGridApp(images)
    app.mainloop()

if __name__ == "__main__":
    show_image_grid()
