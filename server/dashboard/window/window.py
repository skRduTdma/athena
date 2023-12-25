from ..subscriber import Subscriber
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
from PIL import Image
import io

class Window(Subscriber):
    def __init__(self, size = None):
        Subscriber.__init__(self)
        self.size = size

    @abstractmethod
    def _render(self):
        pass

    def render(self) -> Image.Image:
        image_source = self._render()
        
        image = Window._process_to_PIL_image(image_source)
        image = image.resize(self.size)
        return image

    @staticmethod
    def _process_to_PIL_image(image_source):
        if isinstance(image_source, plt.Figure):
            # Handle matplotlib figure
            buffer = io.BytesIO()
            image_source.savefig(buffer, format='png', bbox_inches='tight', transparent=True)
            buffer.seek(0)
            image = Image.open(buffer).convert("RGBA")
            plt.close(image_source)
        elif isinstance(image_source, Image.Image):
            # Handle PIL Image
            image = image_source.convert("RGBA")
        elif isinstance(image_source, bytes):
            # Handle raw image data
            buffer = io.BytesIO(image_source)
            image = Image.open(buffer).convert("RGBA")
        else:
            raise TypeError("Unsupported render output type")

        return image