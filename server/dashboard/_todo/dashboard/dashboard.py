from abc import ABC, abstractmethod
from PIL import Image
import io
import matplotlib.pyplot as plt
from copy import deepcopy

from ..subscriber import Publisher, Subscriber

class Dashboard(Subscriber, ABC):
    def __init__(self, size = None, key_to_attr={}, save_path = None):
        Subscriber.__init__(self)

        self.size = size  # Size as a tuple (width, height)
        self.save_path = save_path
        self.key_to_attr = deepcopy(key_to_attr)

    def render(self):
        output = self._render()
        
        image = self._process_to_PIL_image(output)
        if self.size is None:
            raise ValueError("Size of dashboard is None.")
        elif image.size != self.size:
            image = image.resize(self.size)
        
        # Save the image to the specified path if provided
        if self.save_path:
            image.save(self.save_path, format="PNG")
        return image
    
    @abstractmethod
    def _render(self):
        """
        Abstract method to create the dashboard content.
        Should be implemented by subclasses to render specific dashboard types.
        """
        pass

    def update(self, key, data):
        if key in self.key_to_attr:
            attr_name = self.key_to_attr[key]
            setattr(self, attr_name, data)
            
    def subscribe(self, publisher:Publisher):
        publisher.subscribe(self, *self.key_to_attr.keys())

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