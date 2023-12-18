from abc import ABC, abstractmethod
from PIL import Image
import io
import matplotlib.pyplot as plt

class Dashboard(ABC):
    def __init__(self, size = None):
        self.size = size  # Size as a tuple (width, height)

    def render(self):
        output = self._render()
        image = self._process_to_PIL_image(output)

        if image.size != self.size:
            image = image.resize(self.size)

        # Convert the image back to PNG data
        png_buffer = io.BytesIO()
        image.save(png_buffer, format="PNG")
        png_data = png_buffer.getvalue()
        return png_data
    
    @abstractmethod
    def _render(self):
        """
        Abstract method to create the dashboard content.
        Should be implemented by subclasses to render specific dashboard types.
        """
        pass

    @staticmethod
    def _process_to_PIL_image(output):
        """
        Process the output from _render method and convert it to a PIL Image.
        """
        if isinstance(output, plt.Figure):
            # Handle matplotlib figure
            buffer = io.BytesIO()
            output.savefig(buffer, format='png', bbox_inches='tight')
            buffer.seek(0)
            image = Image.open(buffer)
        elif isinstance(output, Image.Image):
            # Handle PIL Image
            image = output
        elif isinstance(output, bytes):
            # Handle raw image data
            buffer = io.BytesIO(output)
            image = Image.open(buffer)
        else:
            raise TypeError("Unsupported render output type")

        return image