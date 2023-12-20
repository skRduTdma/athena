import os
import sys
from PIL import ImageFont

_font_path = {
    "JalnanGothic": "JalnanGothic.otf"
}

class FontLoader():
    # relevant path

    @staticmethod
    def available_fonts():
        return _font_path.keys()
    
    @staticmethod
    def is_font_available(font_name):
        return font_name in _font_path
    
    @staticmethod
    def get_font(font_name, font_size = 50):
        if not FontLoader.is_font_available(font_name):
            raise ValueError(f"Font {font_name} is not available.")
        
        # Get the directory of the current file (font_loader.py)
        dir_path = os.path.dirname(os.path.abspath(__file__))

        # Append the relative font directory and font file name
        abs_path = os.path.join(dir_path, _font_path[font_name])
        return ImageFont.truetype(abs_path, font_size)