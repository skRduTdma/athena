from .window import Window

from .basic_hat_status_window import BasicHatStatusWindow
from .basic_hat_variation_window import BasicHatVariationWindow
from .text_window import TextWindow
from .plot_window import PlotWindow
from .image_window import ImageWindow

class WindowFactory:
    _window_type_to_class = {
    "basic_hat_status": BasicHatStatusWindow,
    "basic_hat_variation": BasicHatVariationWindow,
    "text": TextWindow,
    "plot": PlotWindow,
    'image': ImageWindow
    }

    @staticmethod
    def build(window_type, **kwargs) -> Window:
        if window_type in WindowFactory._window_type_to_class:
            return WindowFactory._window_type_to_class[window_type](**kwargs)
        else:
            raise ValueError(f"Unknown window type: {window_type}")