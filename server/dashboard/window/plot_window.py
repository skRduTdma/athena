import matplotlib.pyplot as plt
from io import BytesIO
from PIL import Image

from .window import Window

class PlotWindow(Window):
    def __init__(self, size=None):
        super().__init__()
        self.size = size if size is not None else (100, 100)  # Default size
        self.data_to_plot = None
        
        self._subscribing_keys = ["data_to_plot"]

    def subscribing_keys(self):
        return self._subscribing_keys

    def _render(self):
        if self.data_to_plot is None:
            raise ValueError("Data not set")

        # Convert size from pixels to inches for matplotlib (DPI=100)
        fig_size = (self.size[0] / 100, self.size[1] / 100)
        fig, ax = plt.subplots(figsize=fig_size)
        ax.plot(self.data_to_plot)
        ax.set_title("Graph Window")
        
        return fig
    