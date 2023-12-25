from PIL import Image

from .window import Window

class ImageWindow(Window):
    def __init__(self, size=None, image_path=None):
        super().__init__()
        self.size = size if size is not None else (100, 100)  # Default size

        self.image_path = image_path
        self._subscribing_keys = ["image_path"]

    def subscribing_keys(self):
        return self._subscribing_keys

    def _render(self):
        if self.image_path is None:
            raise ValueError("Image path not set")

        # Load the image
        img = Image.open(self.image_path)

        # Resize the image if the size is specified and it's different from the original image size
        if self.size and img.size != self.size:
            img = img.resize(self.size, Image.Resampling.LANCZOS)

        return img

    # Method to set the path for the image
    def set_image_path(self, path):
        self.image_path = path
