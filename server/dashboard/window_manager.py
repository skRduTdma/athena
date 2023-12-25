import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from PIL import Image
import io

from .window import Window

class WindowManager():
    def __init__(self, size=(100, 100)):
        self._size = size
        self.windows = []

        # using relative window size, position
        # absolute size, position is calculated when rendering
        self._total_relative_size = (0, 0)

    def add_window(self, window: Window, relative_position: tuple, relative_size: tuple) -> None:
        self.windows.append((window, relative_position, relative_size))
        self.total_relative_size = (
            max(self.total_relative_size[0], relative_position[0] + relative_size[0]),
            max(self.total_relative_size[1], relative_position[1] + relative_size[1])
        )

    def render(self) -> Image.Image:
        full_image = Image.new('RGBA', self.size, (0, 0, 0, 0))

        for window, rel_pos, _ in self.windows:
            absolute_pos = self._get_absolute_position(rel_pos)
            window_image = window.render()
            if window_image.mode != 'RGBA':
                window_image = window_image.convert('RGBA')
            full_image.paste(window_image, absolute_pos, mask=window_image)

        return full_image
    
    def _get_absolute_position(self, relative_position):
        return (
            int(self.size[0] * relative_position[0] / self.total_relative_size[0]),
            int(self.size[1] * relative_position[1] / self.total_relative_size[1])
        )

    @property
    def size(self):
        return self._size  

    @size.setter
    def size(self, value):
        self._size = value
        self._recalculate_window_sizes()

    @property
    def total_relative_size(self):
        return self._total_relative_size

    @total_relative_size.setter
    def total_relative_size(self, value):
        self._total_relative_size = value
        self._recalculate_window_sizes()

    def _recalculate_window_sizes(self):
        for window, _, rel_size in self.windows:
            window.size = self._get_absolute_size(rel_size)

    def _get_absolute_size(self, relative_size):
        return (    
            int(self.size[0] * relative_size[0] / self.total_relative_size[0]),
            int(self.size[1] * relative_size[1] / self.total_relative_size[1])
        )